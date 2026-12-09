"""Run Costco (project1) and Meridian (project2) from one shared 10-year rate.

    python system.py              # the rate in config.json; saved AI run, no API key needed
    python system.py --live-ai    # also makes a new guarded model call (needs GENAI_API_KEY)

Costco: the rate enters the cost of equity (rate + beta x ERP) and the pretax
cost of debt (rate + AA spread) for the low/base/high WACC. Every other WACC
input, the pro-forma and the DCF logic are Project 1's, unchanged.
Meridian: the rate is the 10-year sleeve's return in the Signal stress row,
replacing the DGS10 value Project 2 read itself. The base case keeps the
4.30% course training return, as Project 2 specifies.
FCFF reconciliation: by default, the saved guard-verified AI run is
re-reconciled in code with the recorded analyst adjustments (no API call).
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

from config import check_rate_dates, load_rate

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / "project1" / "src"), str(ROOT / "project2"), str(ROOT / "ai")]

import fcff_dcf  # noqa: E402  (project1)
import lab13_mandate as meridian_model  # noqa: E402  (project2)
import fcff_gap  # noqa: E402  (AI component)

P1_WACC = ROOT / "project1" / "data" / "wacc_inputs.json"
HURDLE, RESERVE = .065, .03  # Project 2 verify_project2.py defaults
BETAS = {"wacc_low_beta": "beta", "wacc_base": "beta_adjusted_reference",
         "wacc_high_beta": "beta_high"}
SAVED_AI_RUN = "20261209T214254Z"  # guard-verified run the analyst reviewed and adjusted


def costco_wacc(rate: float) -> dict:
    """Project 1's saved WACC inputs with the risk-free rate set to `rate`."""
    w = json.loads(P1_WACC.read_text())
    debt_pre_tax = rate + w["cost_of_debt_credit_spread"]
    debt_after_tax = debt_pre_tax * (1 - w["cost_of_debt_tax_rate"])
    out = dict(w, risk_free_rate=rate, cost_of_debt_pre_tax=debt_pre_tax,
               cost_of_debt_after_tax=debt_after_tax)
    for key, beta in BETAS.items():
        equity = rate + w[beta] * w["equity_risk_premium"]
        # Rounded to 9 decimals, the precision Project 1 saved its WACCs at.
        out[key] = round(equity * w["capital_weights_equity"]
                         + debt_after_tax * w["capital_weights_debt"], 9)
    out["wacc_adjusted_beta_reference"] = out["wacc_base"]
    return out


def run_costco(rate_info: dict, out_dir: Path) -> dict:
    wacc = costco_wacc(rate_info["rate"])
    if wacc["valuation_date"] != rate_info["decision_date"]:
        raise ValueError("Costco valuation date differs from the decision date.")
    wacc.update(risk_free_rate_date=rate_info["rate_observation_date"],
                risk_free_rate_source=f"DGS10 ALFRED vintage {rate_info['vintage']} via capstone config.json")
    wacc_path, out_path = out_dir / "costco_wacc_inputs.json", out_dir / "costco_fcff_dcf_output.txt"
    wacc_path.write_text(json.dumps(wacc, indent=2) + "\n")
    saved = fcff_dcf.WACC_PATH, fcff_dcf.OUTPUT_PATH
    fcff_dcf.WACC_PATH, fcff_dcf.OUTPUT_PATH = wacc_path, out_path
    try:
        text = fcff_dcf.run()
    finally:
        fcff_dcf.WACC_PATH, fcff_dcf.OUTPUT_PATH = saved
    ronic = dict(re.findall(r"^(low|base|high) RONIC .*\$([\d,.]+)$", text, re.M))
    return {
        "decision_date": wacc["valuation_date"], "vintage": rate_info["vintage"],
        "rate_observation_date": wacc["risk_free_rate_date"], "rate": wacc["risk_free_rate"],
        "wacc": {k: wacc[k] for k in BETAS},
        "value_per_share": {k: float(v.replace(",", "")) for k, v in ronic.items()},
        "checks": "PASS" if "PASS:" in text else "FAIL",
    }


def mix(answer):
    if answer is None:
        return None
    weights, ret, vol, reserve = answer
    return {"weights": [round(x, 2) for x in weights], "return": round(ret, 6),
            "volatility": round(vol, 6), "loss95": round(meridian_model.loss95(ret, vol), 6),
            "reserve": round(reserve, 2)}


def run_meridian(rate_info: dict) -> dict:
    limit = meridian_model.LOSS_LIMIT
    return {
        "decision_date": rate_info["decision_date"], "vintage": rate_info["vintage"],
        "rate_observation_date": rate_info["rate_observation_date"], "rate": rate_info["rate"],
        "training_ten_year_return": float(meridian_model.MEANS[1]),
        "base_case": mix(meridian_model.search(HURDLE, RESERVE, loss_limit=limit)),
        "signal_stress": mix(meridian_model.search(HURDLE, RESERVE, loss_limit=limit,
                                                   ten_year_return=rate_info["rate"])),
    }


def check_consistency(result: dict) -> None:
    """Fail loudly if the components did not use the config's dates, vintage and rate."""
    config = result["config"]
    check_rate_dates(config)
    for name in ("costco", "meridian"):
        for field in ("decision_date", "rate_observation_date", "vintage", "rate"):
            if result[name][field] != config[field]:
                raise AssertionError(f"{name} used {field}={result[name][field]!r}; "
                                     f"config says {config[field]!r}")


def run_system(rate_info: dict, out_dir: Path) -> dict:
    check_rate_dates(rate_info)  # before either model runs
    out_dir.mkdir(parents=True, exist_ok=True)
    result = {"config": rate_info, "costco": run_costco(rate_info, out_dir),
              "meridian": run_meridian(rate_info)}
    check_consistency(result)
    (out_dir / "system_output.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def ai_key_available() -> bool:
    if os.environ.get("GENAI_API_KEY", "").strip():
        return True
    env = ROOT / ".env"
    return env.exists() and any(line.partition("=")[0].strip() == "GENAI_API_KEY" and line.partition("=")[2].strip()
                                for line in env.read_text().splitlines())


def run_reconciliation(mode: str = "saved") -> dict:
    """FCFF gap reconciliation. 'saved' (default) needs no key; 'live' makes a new guarded model call."""
    if mode == "saved":
        result = fcff_gap.reconcile_saved_run(SAVED_AI_RUN)
        return dict(result, ai_mode=f"saved: guard-verified run {SAVED_AI_RUN} re-reconciled in code, with the "
                                    "guard re-run on its saved raw output and the current excerpt; "
                                    "no API call, no key needed")
    if mode == "live":
        if not ai_key_available():
            raise SystemExit("Live AI mode needs GENAI_API_KEY in the environment or in .env, and it is not set. "
                             "Run without --live-ai to use the saved guard-verified run.")
        summary = fcff_gap.run_fcff_gap_review()
        return dict(summary, ai_mode=f"live: new call to {fcff_gap.MODEL}, run {summary['run']}")
    raise ValueError(f"Unknown AI mode {mode!r}; use 'saved' or 'live'.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--live-ai", action="store_true", help="make a new guarded model call (needs GENAI_API_KEY)")
    args = parser.parse_args()
    if args.live_ai and not ai_key_available():
        run_reconciliation("live")  # exits with the missing-key message before any model runs
    rate_info = load_rate()
    name = rate_info["experiment"] and f"experiment_{rate_info['experiment']}"
    out_dir = ROOT / "records" / (name or f"baseline_{rate_info['decision_date']}")
    result = run_system(rate_info, out_dir)
    print(json.dumps(result, indent=2))
    print(f"Saved to {out_dir.relative_to(ROOT)}/")
    reconciliation = run_reconciliation("live" if args.live_ai else "saved")
    print(f"\nAI mode: {reconciliation['ai_mode']}")
    print(f"FCFF reconciliation: {reconciliation['status']}")


if __name__ == "__main__":
    main()
