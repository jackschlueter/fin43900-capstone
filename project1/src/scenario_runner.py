"""Run a named downside through the FY2026-based pro-forma and FCFF DCF."""

import json
import math
import sys
from pathlib import Path

from COST_three_statement_2027_2031 import forecast
from fcff_dcf import (bridge_value, build_fcff, enterprise_value,
                      validate_bridge, validate_monotonicity)


ROOT = Path(__file__).resolve().parent.parent
SCENARIOS_PATH = ROOT / "data" / "scenarios.json"
ASSUMPTIONS_PATH = ROOT / "data" / "COST_FY2026_forecast_assumptions.json"
WACC_PATH = ROOT / "data" / "wacc_inputs.json"
BRIDGE_PATH = ROOT / "data" / "bridge_inputs.json"
MARKET_PATH = ROOT / "data" / "market_inputs.json"
OUTPUT_PATH = ROOT / "outputs" / "scenario_output.txt"
SCENARIO = "membership_erosion"
DRIVERS = ("PAID_MEMBER_GROWTH", "MERCHANDISE_GROSS_MARGIN")


class MissingScenarioInputsError(Exception):
    pass


def scenario_overrides(base_assumptions):
    saved = json.loads(SCENARIOS_PATH.read_text())
    if set(saved) != {SCENARIO}:
        raise ValueError(f"scenarios.json must contain only {SCENARIO}")
    scenario = saved[SCENARIO]
    if not isinstance(scenario, dict) or set(scenario) != set(DRIVERS):
        raise ValueError(f"{SCENARIO} must contain only {', '.join(DRIVERS)}")
    missing = []
    overrides = {}
    for driver in DRIVERS:
        entry = scenario[driver]
        if not isinstance(entry, dict) or set(entry) != {"value", "unit", "reason"}:
            raise ValueError(f"{SCENARIO}.{driver} needs value, unit, and reason")
        missing.extend(f"{driver}.{field}" for field in ("value", "unit", "reason")
                       if entry[field] is None)
        if any(entry[field] is None for field in ("value", "unit", "reason")):
            continue
        value = entry["value"]
        if (isinstance(value, bool) or not isinstance(value, (int, float))
                or not math.isfinite(value)):
            raise ValueError(f"{SCENARIO}.{driver}.value must be a finite number")
        if entry["unit"] != "decimal rate":
            raise ValueError(f"{SCENARIO}.{driver}.unit must be 'decimal rate'")
        if not isinstance(entry["reason"], str) or not entry["reason"].strip():
            raise ValueError(f"{SCENARIO}.{driver}.reason must explain the downside")
        if not 0 <= value < base_assumptions[driver]:
            raise ValueError(f"{SCENARIO}.{driver}.value must be nonnegative and "
                             f"below base {base_assumptions[driver]:.4%}")
        overrides[driver] = value
    return overrides, missing


def value_case(overrides, saved_assumptions, wacc, bridge):
    proforma = forecast(overrides)
    if not proforma["checks"].startswith("PASS:"):
        raise AssertionError("Pro-forma articulation checks did not pass")
    assumptions = proforma["assumptions"]
    fcff = build_fcff(proforma, assumptions["TAX_RATE"])
    growth = assumptions["TERMINAL_GROWTH"]
    ronic = saved_assumptions["terminal_ronic_cases"]["base"]["value"]
    rates = {"low": wacc["wacc_low_beta"], "base": wacc["wacc_base"],
             "high": wacc["wacc_high_beta"]}
    if not rates["low"] < rates["base"] < rates["high"]:
        raise ValueError("WACC must satisfy low < base < high")
    growth_grid = saved_assumptions["terminal_growth_grid"]
    if growth not in growth_grid or sorted(set(growth_grid)) != growth_grid:
        raise ValueError("Terminal-growth grid must be increasing and include base growth")
    grid = {
        name: {
            g: bridge_value(enterprise_value(fcff, rate, g, ronic)["enterprise_value"],
                            bridge)[1]
            for g in growth_grid
        }
        for name, rate in rates.items()
    }
    validate_monotonicity(grid, ("low", "base", "high"), growth_grid)
    ev = enterprise_value(fcff, rates["base"], growth, ronic)["enterprise_value"]
    share_value = bridge_value(ev, bridge)[1]
    final = proforma["rows"][-1]
    return {"revenue": final["revenue"], "ebit": final["ebit"],
            "fcff": fcff[-1]["fcff"], "value_per_share": share_value,
            "checks": "PASS: filing, opening balance sheet, every forecast-year articulation, "
                      "terminal-growth domain, WACC/growth monotonicity, and bridge"}


def run():
    saved_assumptions = json.loads(ASSUMPTIONS_PATH.read_text())
    base_assumptions = saved_assumptions["base_assumptions"]
    wacc = json.loads(WACC_PATH.read_text())
    market = json.loads(MARKET_PATH.read_text())
    if (saved_assumptions["valuation_date"] != wacc["valuation_date"]
            or market["valuation_date"] != wacc["valuation_date"]
            or market["cost_close_price_date"] != wacc["valuation_date"]):
        raise ValueError("Scenario, WACC, and market valuation dates must match")
    bridge = validate_bridge(json.loads(BRIDGE_PATH.read_text()), wacc)
    base = value_case({}, saved_assumptions, wacc, bridge)
    overrides, missing = scenario_overrides(base_assumptions)
    lines = [f"Costco downside scenario: {SCENARIO}",
             f"Valuation date: {wacc['valuation_date']}",
             f"WACC: {wacc['wacc_base']:.4%}; RONIC: "
             f"{saved_assumptions['terminal_ronic_cases']['base']['value']:.2%}",
             "Amounts: USD millions except value per share.",
             "Scenario changes only the listed drivers for FY2027–FY2031; "
             "all other assumptions stay at base.", "",
             f"{'FY2031 measure':<28}{'Base':>16}{SCENARIO:>24}"]
    labels = (("Revenue", "revenue"), ("EBIT", "ebit"),
              ("FCFF", "fcff"), ("Value per share", "value_per_share"))
    if missing:
        for label, key in labels:
            base_text = (f"${base[key]:,.2f}" if key == "value_per_share"
                         else f"{base[key]:,.2f}")
            lines.append(f"{label:<28}{base_text:>16}{'INPUT NEEDED':>24}")
        lines += ["", base["checks"],
                  "SCENARIO NOT RUN: fill these fields in data/scenarios.json:",
                  *[f"  {SCENARIO}.{field}" for field in missing],
                  "Use unit 'decimal rate' for both drivers; values must be below base."]
        OUTPUT_PATH.write_text("\n".join(lines) + "\n")
        raise MissingScenarioInputsError(f"{len(missing)} scenario fields are null; "
                                         f"see {OUTPUT_PATH}")
    downside = value_case(overrides, saved_assumptions, wacc, bridge)
    for label, key in labels:
        left = (f"${base[key]:,.2f}" if key == "value_per_share"
                else f"{base[key]:,.2f}")
        right = (f"${downside[key]:,.2f}" if key == "value_per_share"
                 else f"{downside[key]:,.2f}")
        lines.append(f"{label:<28}{left:>16}{right:>24}")
    lines += ["", base["checks"], downside["checks"]]
    OUTPUT_PATH.write_text("\n".join(lines) + "\n")
    return OUTPUT_PATH.read_text()


if __name__ == "__main__":
    try:
        print(run(), end="")
    except MissingScenarioInputsError as exc:
        print(f"STOP: {exc}", file=sys.stderr)
        raise SystemExit(2) from None
