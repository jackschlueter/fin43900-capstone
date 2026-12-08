"""FCFF DCF from the saved FY2027–FY2031 three-statement pro-forma.

The DCF stops until the user supplies every bridge field and a base WACC.
All monetary values are USD millions except per-share values.
"""

import hashlib
import json
import math
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
PROFORMA_PATH = ROOT / "outputs" / "COST_three_statement_2027_2031.json"
MODEL_PATH = ROOT / "src" / "COST_three_statement_2027_2031.py"
REPORTED_PATH = ROOT / "data" / "COST_FY2026_reported_inputs.json"
ASSUMPTIONS_PATH = ROOT / "data" / "COST_FY2026_forecast_assumptions.json"
WACC_PATH = ROOT / "data" / "wacc_inputs.json"
BRIDGE_PATH = ROOT / "data" / "bridge_inputs.json"
MARKET_PATH = ROOT / "data" / "market_inputs.json"
OUTPUT_PATH = ROOT / "outputs" / "fcff_dcf_output.txt"
BRIDGE_FIELDS = ("cash", "excess_cash_treatment", "debt", "lease_liabilities",
                 "leases_as_debt", "diluted_shares_at_valuation_date")
TOLERANCE = 1e-7


class MissingInputsError(Exception):
    pass


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_close(label, actual, expected):
    if not math.isclose(actual, expected, rel_tol=1e-10, abs_tol=TOLERANCE):
        raise AssertionError(f"{label} does not reconcile: {actual:,.6f} vs {expected:,.6f}")


def load_proforma():
    result = json.loads(PROFORMA_PATH.read_text())
    if result["base_year"] != 2026 or [r["year"] for r in result["rows"]] != list(range(2027, 2032)):
        raise ValueError("Pro-forma must contain FY2026 opening and FY2027–FY2031 forecast")
    for key, path in (("reported_sha256", REPORTED_PATH),
                      ("assumptions_sha256", ASSUMPTIONS_PATH),
                      ("model_sha256", MODEL_PATH)):
        if result[key] != sha256(path):
            raise ValueError(f"Saved pro-forma is stale: {path.name} changed; rerun "
                             "python3 src/COST_three_statement_2027_2031.py")
    if not result["checks"].startswith("PASS:"):
        raise AssertionError("Pro-forma articulation checks did not pass")
    return result


def operating_nwc(row):
    return (row["receivables"] + row["inventory"] + row["other_current_assets"]
            - row["accounts_payable"] - row["accrued_payroll"]
            - row["member_rewards"] - row["deferred_fees"]
            - row["other_current_liabilities"])


def build_fcff(proforma, tax_rate):
    if isinstance(tax_rate, bool) or not isinstance(tax_rate, (int, float)) or not 0 <= tax_rate < 1:
        raise ValueError("TAX_RATE in saved assumptions must be in [0, 1)")
    previous_nwc = operating_nwc(proforma["opening"])
    fcff_rows = []
    for row in proforma["rows"]:
        nwc = operating_nwc(row)
        increase_nwc = nwc - previous_nwc
        require_close(f"FY{row['year']} NWC increase versus pro-forma",
                      increase_nwc, row["increase_nwc"])
        after_tax_ebit = row["ebit"] * (1 - tax_rate)
        fcff = after_tax_ebit + row["depreciation"] - row["capex"] - increase_nwc
        fcff_rows.append({
            "year": row["year"], "ebit": row["ebit"],
            "tax_rate": tax_rate, "ebit_after_tax": after_tax_ebit,
            "depreciation_and_amortization": row["depreciation"],
            "capex": row["capex"], "operating_nwc": nwc,
            "increase_nwc": increase_nwc, "fcff": fcff,
        })
        previous_nwc = nwc
    return fcff_rows


def nonnegative_number(name, value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
        raise ValueError(f"bridge_inputs.json {name} must be a nonnegative number")
    return float(value)


def eligible_cash(cash, treatment):
    if treatment == "all":
        return cash
    if treatment == "none":
        return 0.0
    if isinstance(treatment, dict):
        method = treatment.get("method")
        if method == "amount":
            amount = nonnegative_number("excess_cash_treatment.amount_millions",
                                        treatment.get("amount_millions"))
            if amount > cash:
                raise ValueError("Excess cash amount cannot exceed cash")
            return amount
        if method == "above_minimum":
            minimum = nonnegative_number("excess_cash_treatment.minimum_cash_millions",
                                         treatment.get("minimum_cash_millions"))
            return max(0.0, cash - minimum)
    raise ValueError("excess_cash_treatment must be 'all', 'none', "
                     "{'method': 'amount', 'amount_millions': number}, or "
                     "{'method': 'above_minimum', 'minimum_cash_millions': number}")


def validate_bridge(bridge, wacc):
    cash = nonnegative_number("cash", bridge["cash"])
    debt = nonnegative_number("debt", bridge["debt"])
    leases = nonnegative_number("lease_liabilities", bridge["lease_liabilities"])
    shares = nonnegative_number("diluted_shares_at_valuation_date",
                                bridge["diluted_shares_at_valuation_date"])
    if shares <= 0:
        raise ValueError("diluted_shares_at_valuation_date must be positive")
    if not isinstance(bridge["leases_as_debt"], bool):
        raise ValueError("leases_as_debt must be true or false")
    reported = json.loads(REPORTED_PATH.read_text())
    balance = reported["balance_sheet"]
    require_close("Bridge cash versus FY2026 filing", cash,
                  balance["cash_and_cash_equivalents"])
    require_close("Bridge debt versus FY2026 filing", debt,
                  balance["current_portion_of_long_term_debt"]
                  + balance["long_term_debt_excluding_current_portion"])
    require_close("Bridge leases versus FY2026 filing", leases,
                  reported["lease_note_separate_from_reported_debt"]["total_lease_liabilities"])
    lease_flag = bridge["leases_as_debt"]
    if lease_flag != wacc["capital_weights_debt_includes_lease_liabilities"]:
        raise AssertionError("Bridge lease flag disagrees with WACC debt policy")
    if not wacc["capital_weights_debt_includes_current_portion"]:
        raise AssertionError("WACC debt must include the current portion")
    expected_weight_debt = debt + (leases if lease_flag else 0.0)
    require_close("WACC debt versus bridge debt", wacc["capital_weights_debt_millions"],
                  expected_weight_debt)
    require_close("Saved bridge debt versus calculated bridge debt",
                  wacc["enterprise_to_equity_bridge_debt_millions"], expected_weight_debt)
    market_cap = wacc["capital_weights_market_cap_millions"]
    require_close("WACC equity weight", wacc["capital_weights_equity"],
                  market_cap / (market_cap + expected_weight_debt))
    require_close("WACC debt weight", wacc["capital_weights_debt"],
                  expected_weight_debt / (market_cap + expected_weight_debt))
    if lease_flag and not 0 <= wacc["cost_of_debt_after_tax"] < 1:
        raise ValueError("WACC debt cost must be supplied for the lease-inclusive policy")
    return {
        "cash": cash, "eligible_cash": eligible_cash(cash, bridge["excess_cash_treatment"]),
        "debt": debt, "lease_liabilities": leases,
        "leases_as_debt": lease_flag, "debt_subtracted": expected_weight_debt,
        "diluted_shares": shares,
    }


def enterprise_value(fcff_rows, discount_rate, terminal_growth, return_on_new_capital):
    if not 0 < discount_rate < 1:
        raise ValueError("Every WACC must be in (0, 1)")
    if not -1 < terminal_growth < discount_rate:
        raise ValueError(f"Terminal growth {terminal_growth:.4%} must be below "
                         f"WACC {discount_rate:.4%} and above -100%")
    if (isinstance(return_on_new_capital, bool)
            or not isinstance(return_on_new_capital, (int, float))
            or not math.isfinite(return_on_new_capital)
            or return_on_new_capital <= terminal_growth):
        raise ValueError(f"RONIC {return_on_new_capital} must exceed terminal growth "
                         f"{terminal_growth:.2%}")
    pv_explicit = sum(row["fcff"] / (1 + discount_rate) ** index
                      for index, row in enumerate(fcff_rows, start=1))
    terminal_nopat = fcff_rows[-1]["ebit_after_tax"] * (1 + terminal_growth)
    reinvestment_rate = terminal_growth / return_on_new_capital
    terminal_reinvestment = terminal_nopat * reinvestment_rate
    terminal_fcff = terminal_nopat - terminal_reinvestment
    if terminal_fcff <= 0:
        raise ValueError("Terminal FCFF must be positive")
    terminal_value = terminal_fcff / (discount_rate - terminal_growth)
    pv_terminal = terminal_value / (1 + discount_rate) ** len(fcff_rows)
    ev = pv_explicit + pv_terminal
    if ev <= 0:
        raise ValueError("Enterprise value must be positive")
    return {"pv_explicit_fcff": pv_explicit, "terminal_value_at_year_5": terminal_value,
            "pv_terminal_value": pv_terminal, "enterprise_value": ev,
            "terminal_share_of_ev": pv_terminal / ev,
            "terminal_nopat": terminal_nopat, "terminal_reinvestment_rate": reinvestment_rate,
            "terminal_reinvestment": terminal_reinvestment, "terminal_fcff": terminal_fcff}


def old_terminal_method(fcff_rows, discount_rate, terminal_growth, bridge):
    if not -1 < terminal_growth < discount_rate:
        raise ValueError("Terminal growth must be below WACC for the old method")
    terminal_fcff = fcff_rows[-1]["fcff"] * (1 + terminal_growth)
    pv_explicit = sum(row["fcff"] / (1 + discount_rate) ** index
                      for index, row in enumerate(fcff_rows, start=1))
    terminal_value = terminal_fcff / (discount_rate - terminal_growth)
    ev = pv_explicit + terminal_value / (1 + discount_rate) ** len(fcff_rows)
    return {"terminal_fcff": terminal_fcff, "enterprise_value": ev,
            "value_per_share": bridge_value(ev, bridge)[1]}


def bridge_value(ev, bridge):
    equity = ev + bridge["eligible_cash"] - bridge["debt_subtracted"]
    per_share = equity / bridge["diluted_shares"]
    require_close("Enterprise-to-equity bridge", equity - bridge["eligible_cash"]
                  + bridge["debt_subtracted"], ev)
    require_close("Bridge value per share", per_share * bridge["diluted_shares"], equity)
    return equity, per_share


def validate_monotonicity(grid, wacc_keys, growth_grid):
    for growth in growth_grid:
        values = [grid[key][growth] for key in wacc_keys]
        if not values[0] > values[1] > values[2]:
            raise AssertionError(f"Value does not fall as WACC rises at g={growth:.2%}")
    for key in wacc_keys:
        values = [grid[key][growth] for growth in growth_grid]
        if not all(left < right for left, right in zip(values, values[1:])):
            raise AssertionError(f"Value does not rise as terminal growth rises at {key} WACC")


def reverse_terminal_growth(target_price, base_wacc, fcff_rows, bridge,
                            return_on_new_capital):
    target_equity = target_price * bridge["diluted_shares"]
    target_ev = target_equity - bridge["eligible_cash"] + bridge["debt_subtracted"]
    explicit = sum(row["fcff"] / (1 + base_wacc) ** index
                   for index, row in enumerate(fcff_rows, start=1))
    terminal_needed_at_year_5 = (target_ev - explicit) * (1 + base_wacc) ** len(fcff_rows)
    if terminal_needed_at_year_5 <= 0:
        raise ValueError("Market price implies a nonpositive terminal value; reverse DCF unavailable")
    lower, upper = -1 + 1e-10, base_wacc - 1e-10
    for _ in range(100):
        implied_growth = (lower + upper) / 2
        value = enterprise_value(fcff_rows, base_wacc, implied_growth,
                                 return_on_new_capital)["enterprise_value"]
        if value < target_ev:
            lower = implied_growth
        else:
            upper = implied_growth
    implied_growth = (lower + upper) / 2
    check_ev = enterprise_value(fcff_rows, base_wacc, implied_growth,
                                return_on_new_capital)["enterprise_value"]
    require_close("Reverse DCF target EV", check_ev, target_ev)
    return implied_growth, target_ev


def render_fcff(fcff_rows):
    lines = ["Costco FY2027–FY2031 FCFF build | USD millions",
             "Source: saved FY2026-based three-statement pro-forma", ""]
    for row in fcff_rows:
        lines += [f"FY{row['year']}",
                  f"  EBIT                                    {row['ebit']:>14,.2f}",
                  f"  × (1 − tax rate {row['tax_rate']:.2%}) = EBIT after tax {row['ebit_after_tax']:>14,.2f}",
                  f"  + D&A                                   {row['depreciation_and_amortization']:>14,.2f}",
                  f"  − capital spending                      {row['capex']:>14,.2f}",
                  f"  − increase in operating NWC             {row['increase_nwc']:>14,.2f}",
                  f"  = FCFF                                  {row['fcff']:>14,.2f}", ""]
    return lines


def run():
    proforma = load_proforma()
    assumptions = json.loads(ASSUMPTIONS_PATH.read_text())
    if assumptions["base_assumptions"] != proforma["assumptions"]:
        raise AssertionError("Pro-forma assumptions differ from FY2026-reviewed input assumptions")
    tax_rate = assumptions["base_assumptions"]["TAX_RATE"]
    terminal_growth = assumptions["base_assumptions"]["TERMINAL_GROWTH"]
    ronic_cases = assumptions["terminal_ronic_cases"]
    if set(ronic_cases) != {"low", "base", "high"}:
        raise ValueError("terminal_ronic_cases must contain low, base, and high")
    for name, entry in ronic_cases.items():
        if not isinstance(entry, dict) or set(entry) != {"value", "basis"}:
            raise ValueError(f"{name} RONIC must have value and basis fields")
        if not isinstance(entry["basis"], str) or not entry["basis"].strip():
            raise ValueError(f"{name} RONIC basis must be nonempty text")
    fcff_rows = build_fcff(proforma, tax_rate)
    lines = render_fcff(fcff_rows)
    wacc = json.loads(WACC_PATH.read_text())
    bridge_inputs = json.loads(BRIDGE_PATH.read_text())
    missing_bridge = [name for name in BRIDGE_FIELDS if bridge_inputs.get(name) is None]
    missing_wacc = [name for name in ("wacc_low_beta", "wacc_base", "wacc_high_beta")
                    if wacc.get(name) is None]
    if missing_bridge or missing_wacc:
        message = ("INPUTS REQUIRED: "
                   + (f"bridge_inputs.json null fields: {', '.join(missing_bridge)}. "
                      if missing_bridge else "")
                   + (f"wacc_inputs.json null fields: {', '.join(missing_wacc)}."
                      if missing_wacc else ""))
        lines.append(message)
        OUTPUT_PATH.write_text("\n".join(lines) + "\n")
        raise MissingInputsError(message)
    bridge = validate_bridge(bridge_inputs, wacc)
    rates = {"low": wacc["wacc_low_beta"], "base": wacc["wacc_base"],
             "high": wacc["wacc_high_beta"]}
    if not rates["low"] < rates["base"] < rates["high"]:
        raise ValueError("WACC must satisfy low < base < high")
    growth_grid = assumptions["terminal_growth_grid"]
    if not growth_grid or terminal_growth not in growth_grid:
        raise ValueError("Terminal-growth grid must include the unchanged base assumption")
    if sorted(set(growth_grid)) != growth_grid:
        raise ValueError("Terminal-growth grid must be strictly increasing")
    old = old_terminal_method(fcff_rows, rates["base"], terminal_growth, bridge)
    terminal_nopat = fcff_rows[-1]["ebit_after_tax"] * (1 + terminal_growth)
    old_share_text = f"${old['value_per_share']:,.2f}"
    lines += ["Terminal RONIC comparison at base WACC and terminal growth",
              f"  Base WACC: {rates['base']:.4%}; terminal growth: {terminal_growth:.2%}",
              "  USD millions except value per share",
              f"{'Method':<19}{'RONIC':>12}{'FY2032 NOPAT':>18}"
              f"{'Reinvest. rate':>18}{'FY2032 FCFF':>18}{'Value/share':>16}",
              f"{'Old FCFF × (1+g)':<19}{'N/A':>12}{terminal_nopat:>18,.2f}{'N/A':>18}"
              f"{old['terminal_fcff']:>18,.2f}{old_share_text:>16}"]
    missing_ronic = [name for name in ("low", "base", "high")
                     if ronic_cases[name]["value"] is None]
    ronic_values = {}
    for name in ("low", "base", "high"):
        value = ronic_cases[name]["value"]
        if value is None:
            lines.append(f"{name + ' RONIC':<19}{'INPUT NEEDED':>12}"
                         f"{terminal_nopat:>18,.2f}{'N/A':>18}{'N/A':>18}{'N/A':>16}")
            continue
        case = enterprise_value(fcff_rows, rates["base"], terminal_growth, value)
        case_share = bridge_value(case["enterprise_value"], bridge)[1]
        ronic_values[name] = case_share
        case_share_text = f"${case_share:,.2f}"
        lines.append(f"{name + ' RONIC':<19}{value:>12.2%}"
                     f"{case['terminal_nopat']:>18,.2f}"
                     f"{case['terminal_reinvestment_rate']:>18.2%}"
                     f"{case['terminal_fcff']:>18,.2f}{case_share_text:>16}")
    lines += ["", "RONIC case bases"]
    for name in ("low", "base", "high"):
        lines.append(f"  {name}: {ronic_cases[name]['basis']}")
    if not missing_ronic and not math.isclose(ronic_cases["low"]["value"], rates["base"],
                                               rel_tol=0, abs_tol=1e-7):
        lines.append(f"  Note: low RONIC {ronic_cases['low']['value']:.2%} is only "
                     f"approximately equal to base WACC {rates['base']:.4%}.")
    if missing_ronic:
        message = ("INPUTS REQUIRED: COST_FY2026_forecast_assumptions.json "
                   "terminal_ronic_cases null fields: " + ", ".join(missing_ronic) + ".")
        lines.append(message)
        OUTPUT_PATH.write_text("\n".join(lines) + "\n")
        raise MissingInputsError(message)
    if not (ronic_cases["low"]["value"] < ronic_cases["base"]["value"]
            < ronic_cases["high"]["value"]):
        raise ValueError("RONIC cases must satisfy low < base < high")
    if not ronic_values["low"] < ronic_values["base"] < ronic_values["high"]:
        raise AssertionError("Value per share must rise with RONIC")
    lines.append("")
    return_on_new_capital = ronic_cases["base"]["value"]
    grid = {}
    for name, rate in rates.items():
        grid[name] = {}
        for growth in growth_grid:
            ev = enterprise_value(fcff_rows, rate, growth,
                                  return_on_new_capital)["enterprise_value"]
            grid[name][growth] = bridge_value(ev, bridge)[1]
    validate_monotonicity(grid, ("low", "base", "high"), growth_grid)
    base = enterprise_value(fcff_rows, rates["base"], terminal_growth,
                            return_on_new_capital)
    equity, per_share = bridge_value(base["enterprise_value"], bridge)
    market = json.loads(MARKET_PATH.read_text())
    if (market["valuation_date"] != wacc["valuation_date"]
            or market["cost_close_price_date"] != market["valuation_date"]):
        raise ValueError("Market close, WACC, and valuation dates must match")
    implied_growth, target_ev = reverse_terminal_growth(
        market["cost_close_price"], rates["base"], fcff_rows, bridge,
        return_on_new_capital)
    lines += ["Enterprise valuation at base WACC", f"  Base WACC: {rates['base']:.4%}",
              f"  Terminal growth: {terminal_growth:.2%}",
              f"  Return on new terminal capital: {return_on_new_capital:.2%}",
              f"  Terminal reinvestment rate (growth / return): "
              f"{base['terminal_reinvestment_rate']:.2%}",
              f"  FY2032 NOPAT: {base['terminal_nopat']:,.2f}",
              f"  − FY2032 reinvestment: {base['terminal_reinvestment']:,.2f}",
              f"  = normalized FY2032 FCFF: {base['terminal_fcff']:,.2f}",
              f"  PV five-year FCFF: {base['pv_explicit_fcff']:,.2f}",
              f"  Terminal value at FY2031: {base['terminal_value_at_year_5']:,.2f}",
              f"  PV terminal value: {base['pv_terminal_value']:,.2f}",
              f"  Enterprise value: {base['enterprise_value']:,.2f}", "",
              "Enterprise-to-equity bridge",
              f"  Enterprise value: {base['enterprise_value']:,.2f}",
              f"  + eligible excess cash: {bridge['eligible_cash']:,.2f}",
              f"  − reported debt: {bridge['debt']:,.2f}",
              f"  − lease liabilities treated as debt: "
              f"{bridge['lease_liabilities'] if bridge['leases_as_debt'] else 0.0:,.2f}",
              f"  Equity value: {equity:,.2f}",
              f"  Diluted shares at valuation date (millions): {bridge['diluted_shares']:,.3f}",
              f"  Value per share: ${per_share:,.2f}",
              f"  PV terminal value / EV: {base['terminal_share_of_ev']:.2%}", "",
              "WACC by terminal growth | value per diluted share",
              "WACC".ljust(16) + "".join(f"{growth:.2%}".rjust(14)
                                               for growth in growth_grid)]
    for name, rate in rates.items():
        lines.append(f"{name} {rate:.4%}".ljust(16)
                     + "".join(f"${grid[name][growth]:,.2f}".rjust(14)
                               for growth in growth_grid))
    lines += ["", f"Reverse DCF against {market['valuation_date']} close "
              f"${market['cost_close_price']:,.2f}",
              f"  Market-implied enterprise value: {target_ev:,.2f}",
              f"  Implied perpetual terminal growth, holding five FCFF years fixed: "
              f"{implied_growth:.2%}",
              "PASS: terminal-growth domain, monotonicity, and bridge checks"]
    OUTPUT_PATH.write_text("\n".join(lines) + "\n")
    return OUTPUT_PATH.read_text()


def main():
    try:
        print(run(), end="")
    except MissingInputsError as exc:
        print(f"{exc}\nPartial FCFF build saved to {OUTPUT_PATH}", file=sys.stderr)
        raise SystemExit(2) from None


if __name__ == "__main__":
    main()
