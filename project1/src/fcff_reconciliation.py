"""Read-only FY2026 actual versus FY2027 forecast FCFF diagnostic.

The FY2026 10-K reports several working-capital movements only as one net
cash-flow line. Never infer those cash-flow lines from balance-sheet changes.
"""

import json
import math
import sys
from pathlib import Path

from fcff_dcf import build_fcff, load_proforma


ROOT = Path(__file__).resolve().parent.parent
REPORTED_PATH = ROOT / "data" / "COST_FY2026_reported_inputs.json"
ASSUMPTIONS_PATH = ROOT / "data" / "COST_FY2026_forecast_assumptions.json"
OUTPUT_PATH = ROOT / "outputs" / "fcff_reconciliation.txt"
FLAG_THRESHOLD = 500.0


def require(data, section, keys):
    missing = [key for key in keys if key not in data]
    if missing:
        raise ValueError(f"Missing {section} line(s): {', '.join(missing)}; no estimate made")


def close(label, actual, expected):
    if not math.isclose(actual, expected, rel_tol=1e-10, abs_tol=1e-6):
        raise AssertionError(f"{label} does not reconcile: {actual:.6f} vs {expected:.6f}")


def row(label, actual, forecast):
    actual_text = "NOT REPORTED" if actual is None else f"{actual:,.2f}"
    forecast_text = f"{forecast:,.2f}"
    if actual is None:
        difference = "N/A"
        flag = "MISSING FY2026 LINE"
    else:
        delta = forecast - actual
        difference = f"{delta:+,.2f}"
        flag = "FLAG > $500m" if abs(delta) > FLAG_THRESHOLD else ""
    return (f"{label:<52}{actual_text:>16}{forecast_text:>16}"
            f"{difference:>16}  {flag}")


def run():
    reported = json.loads(REPORTED_PATH.read_text())
    assumptions = json.loads(ASSUMPTIONS_PATH.read_text())["base_assumptions"]
    proforma = load_proforma()
    actual_income = reported["income_statement"]
    actual_cash = reported["cash_flow_statement"]
    opening = proforma["opening"]
    forecast = proforma["rows"][0]
    if forecast["year"] != 2027:
        raise ValueError("First pro-forma forecast row must be FY2027")

    require(actual_income, "FY2026 income statement", (
        "operating_income", "interest_expense", "income_before_income_taxes",
        "provision_for_income_taxes", "net_income"))
    require(actual_cash, "FY2026 cash flow statement", (
        "net_income", "depreciation_and_amortization", "noncash_lease_expense",
        "stock_based_compensation", "deferred_income_taxes",
        "other_noncash_operating_activities_net", "change_merchandise_inventories",
        "change_accounts_payable", "change_other_operating_assets_and_liabilities_net",
        "net_cash_provided_by_operating_activities", "additions_to_property_and_equipment"))
    close("FY2026 net income", actual_cash["net_income"], actual_income["net_income"])

    actual_tax_rate = (actual_income["provision_for_income_taxes"]
                       / actual_income["income_before_income_taxes"])
    after_tax_interest = actual_income["interest_expense"] * (1 - actual_tax_rate)
    actual_capex = -actual_cash["additions_to_property_and_equipment"]
    actual_fcff = (actual_cash["net_cash_provided_by_operating_activities"]
                   + after_tax_interest - actual_capex)
    forecast_fcff = build_fcff(proforma, assumptions["TAX_RATE"])[0]["fcff"]
    forecast_wc_cash = -forecast["increase_nwc"]

    actual_other_noncash = (actual_cash["noncash_lease_expense"]
                            + actual_cash["deferred_income_taxes"]
                            + actual_cash["other_noncash_operating_activities_net"])
    actual_operating_asset_liability_cash = (
        actual_cash["change_merchandise_inventories"]
        + actual_cash["change_accounts_payable"]
        + actual_cash["change_other_operating_assets_and_liabilities_net"])
    actual_bridge = (actual_income["net_income"] + after_tax_interest
                     + actual_cash["depreciation_and_amortization"]
                     + actual_cash["stock_based_compensation"]
                     + actual_other_noncash
                     + actual_operating_asset_liability_cash - actual_capex)
    forecast_bridge = (forecast["ebit"] * (1 - assumptions["TAX_RATE"])
                       + forecast["depreciation"] + forecast_wc_cash - forecast["capex"])
    close("FY2026 CFO-derived FCFF bridge", actual_bridge, actual_fcff)
    close("FY2027 forecast FCFF bridge", forecast_bridge, forecast_fcff)

    wc_forecast = {
        "Inventories": -(forecast["inventory"] - opening["inventory"]),
        "Receivables": -(forecast["receivables"] - opening["receivables"]),
        "Accounts payable": forecast["accounts_payable"] - opening["accounts_payable"],
        "Accrued liabilities (payroll + rewards)": (
            forecast["accrued_payroll"] - opening["accrued_payroll"]
            + forecast["member_rewards"] - opening["member_rewards"]),
        "Deferred membership fees": forecast["deferred_fees"] - opening["deferred_fees"],
        "Other current assets/liabilities": (
            forecast["other_current_liabilities"] - opening["other_current_liabilities"]
            - forecast["other_current_assets"] + opening["other_current_assets"]),
    }
    close("FY2027 individual working-capital cash effects",
          sum(wc_forecast.values()), forecast_wc_cash)

    missing_actual_wc = (
        "receivables", "accrued liabilities (payroll and member rewards)",
        "deferred membership fees", "other current assets/liabilities")
    # The filing gives only an aggregate $718m for these and other movements.
    lines = [
        "Costco FCFF reconciliation | FY2026 actual vs FY2027 forecast | USD millions",
        f"FY2026 source: {reported['source']}",
        "Difference = FY2027 forecast minus FY2026 actual; FLAG means absolute difference > $500m.",
        "Cash-flow signs: positive = cash inflow / FCFF increase; negative = cash outflow / FCFF decrease.",
        "Inventories: increase = outflow; receivables: increase = outflow.",
        "Accounts payable: increase = inflow; accrued liabilities: increase = inflow.",
        "Deferred membership fees: increase = inflow; other current assets: increase = outflow;",
        "other current liabilities: increase = inflow.",
        "Taxes on EBIT are derived from reported EBIT and the FY2026 effective tax rate;",
        "the 10-K reports tax on total pretax income, not a separate tax-on-EBIT line.",
        "", "Requested line-by-line comparison (cash-flow contribution signs)",
        "This table is partial and does not sum to FCFF because FY2026 individual cash-flow lines are unavailable.",
        f"{'Line':<52}{'FY2026 actual':>16}{'FY2027 forecast':>16}{'Difference':>16}  Flag",
        row("Operating income (EBIT)", actual_income["operating_income"], forecast["ebit"]),
        row("Taxes on EBIT (derived, negative)",
            -actual_income["operating_income"] * actual_tax_rate,
            -forecast["ebit"] * assumptions["TAX_RATE"]),
        row("D&A addback", actual_cash["depreciation_and_amortization"], forecast["depreciation"]),
        row("Stock-based compensation addback",
            actual_cash["stock_based_compensation"], 0.0),
        row("Deferred taxes + other noncash addbacks", actual_other_noncash, 0.0),
        row("Inventories cash effect", actual_cash["change_merchandise_inventories"],
            wc_forecast["Inventories"]),
        row("Receivables cash effect", None, wc_forecast["Receivables"]),
        row("Accounts payable cash effect", actual_cash["change_accounts_payable"],
            wc_forecast["Accounts payable"]),
        row("Accrued liabilities cash effect", None,
            wc_forecast["Accrued liabilities (payroll + rewards)"]),
        row("Deferred membership fees cash effect", None,
            wc_forecast["Deferred membership fees"]),
        row("Other current assets/liabilities cash effect", None,
            wc_forecast["Other current assets/liabilities"]),
        row("Capex cash effect", -actual_capex, -forecast["capex"]),
        row("FCFF", actual_fcff, forecast_fcff),
        "", "Reported FY2026 aggregate other operating assets/liabilities: "
        f"{actual_cash['change_other_operating_assets_and_liabilities_net']:+,.2f}.",
        "This aggregate cannot be split into the missing individual cash-flow rows from the 10-K.",
        "Forecast pro-forma SBC expense: "
        f"{forecast['sbc']:,.2f}; forecast FCFF EXCLUDES its addback.",
        "The forecast also has no separate deferred-tax, other noncash, or lease-expense addbacks.",
        "", "Exact aggregate bridge (reported FY2026 lines; no individual WC estimates)",
        "FY2026 starts with net income plus after-tax interest; FY2027 starts with EBIT after tax.",
        "These starting lines have different income and tax bases; their difference is not solely EBIT change.",
        f"{'Cash-flow contribution':<52}{'FY2026 actual':>16}{'FY2027 forecast':>16}{'Difference':>16}  Flag",
        row("Net income + after-tax interest / EBIT after tax",
            actual_income["net_income"] + after_tax_interest,
            forecast["ebit"] * (1 - assumptions["TAX_RATE"])),
        row("D&A", actual_cash["depreciation_and_amortization"], forecast["depreciation"]),
        row("SBC addback", actual_cash["stock_based_compensation"], 0.0),
        row("Noncash lease expense addback", actual_cash["noncash_lease_expense"], 0.0),
        row("Deferred taxes + other noncash addbacks",
            actual_cash["deferred_income_taxes"]
            + actual_cash["other_noncash_operating_activities_net"], 0.0),
        row("Operating asset/liability cash changes",
            actual_operating_asset_liability_cash, forecast_wc_cash),
        row("Capex", -actual_capex, -forecast["capex"]),
        row("FCFF", actual_fcff, forecast_fcff),
        "", "The FY2026 operating asset/liability aggregate can include items beyond forecast NWC.",
        "FY2026 reported operating asset/liability cash effect: "
        f"{actual_operating_asset_liability_cash:+,.2f}.",
        f"Forecast FY2027 working-capital cash inflow: {forecast_wc_cash:+,.2f}.",
        "The forecast working-capital sign is positive overall; it is not flipped.",
        "Removing all FY2026 non-D&A noncash addbacks mechanically gives "
        f"{actual_fcff - actual_cash['stock_based_compensation'] - actual_other_noncash:,.2f}; "
        "this is a definition check, not a revised valuation input.",
        "", "STOP: The requested full individual working-capital reconciliation is unavailable.",
        "Missing separately reported FY2026 cash-flow lines: " + "; ".join(missing_actual_wc) + ".",
        "No balances were converted into cash-flow estimates; no model, input, or assumption changed.",
    ]
    OUTPUT_PATH.write_text("\n".join(lines) + "\n")
    raise MissingReportedLine("; ".join(missing_actual_wc))


class MissingReportedLine(Exception):
    pass


if __name__ == "__main__":
    try:
        run()
    except MissingReportedLine as exc:
        print(f"STOP: FY2026 10-K does not separately report {exc}.\n"
              f"Partial, source-tied diagnostic saved to {OUTPUT_PATH}", file=sys.stderr)
        raise SystemExit(2) from None
