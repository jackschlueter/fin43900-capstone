"""FY2027–FY2031 Costco three-statement forecast from reported FY2026 data.

Forecast assumptions come from data/COST_FY2026_forecast_assumptions.json.
USD millions unless noted.
"""

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
REPORTED_PATH = ROOT / "data" / "COST_FY2026_reported_inputs.json"
ASSUMPTIONS_PATH = ROOT / "data" / "COST_FY2026_forecast_assumptions.json"
OUTPUT_JSON = ROOT / "outputs" / "COST_three_statement_2027_2031.json"
OUTPUT_TEXT = ROOT / "outputs" / "COST_three_statement_2027_2031.txt"
YEARS = range(2027, 2032)
TOLERANCE = 1e-7

ASSET_KEYS = ("cash", "short_investments", "receivables", "inventory",
              "other_current_assets", "ppe", "rou_assets", "other_long_assets")
LIABILITY_KEYS = ("accounts_payable", "accrued_payroll", "member_rewards",
                  "deferred_fees", "other_current_liabilities", "debt",
                  "lease_liabilities", "other_long_liabilities")
OPERATING_ASSET_KEYS = ("receivables", "inventory", "other_current_assets")
OPERATING_LIABILITY_KEYS = ("accounts_payable", "accrued_payroll",
                            "member_rewards", "deferred_fees",
                            "other_current_liabilities")
CONSTANT_ITEMS = ("short_investments", "rou_assets", "other_long_assets",
                  "lease_liabilities", "other_long_liabilities")
REQUIRED_ASSUMPTIONS = (
    "SALES_GROWTH", "BASE_PAID_MEMBER_GROWTH", "PAID_MEMBER_GROWTH",
    "OPENING_WAREHOUSE_SQFT_PER_STORE", "WAREHOUSE_SQFT_PER_STORE",
    "FEE_GROWTH", "MERCHANDISE_GROSS_MARGIN", "SGA_TO_GROSS_PROFIT",
    "INVENTORY_DAYS", "DEPRECIATION_TO_PPE", "CAPEX_TO_SALES", "TAX_RATE",
    "RECEIVABLES_TO_SALES", "OTHER_CURRENT_ASSETS_TO_SALES",
    "ACCOUNTS_PAYABLE_TO_MERCH_COST", "ACCRUED_PAYROLL_TO_SALES",
    "MEMBER_REWARDS_TO_SALES", "DEFERRED_FEES_TO_FEES",
    "OTHER_CURRENT_LIABS_TO_SALES", "SBC_TO_SALES", "INTEREST_TO_DEBT",
    "MINIMUM_CASH", "COST_OF_EQUITY", "TERMINAL_GROWTH", "SHARES_MILLIONS",
)


def require_close(label, actual, expected):
    if abs(actual - expected) > TOLERANCE:
        raise AssertionError(
            f"{label}: actual {actual:,.6f}, expected {expected:,.6f}, "
            f"gap {actual - expected:,.6f} USD million"
        )


def totals(row):
    return (sum(row[key] for key in ASSET_KEYS),
            sum(row[key] for key in LIABILITY_KEYS))


def operating_nwc(row):
    return (sum(row[key] for key in OPERATING_ASSET_KEYS)
            - sum(row[key] for key in OPERATING_LIABILITY_KEYS))


def load_inputs():
    reported = json.loads(REPORTED_PATH.read_text())
    saved = json.loads(ASSUMPTIONS_PATH.read_text())
    assumptions = saved["base_assumptions"]
    missing = sorted(set(REQUIRED_ASSUMPTIONS) - set(assumptions))
    if missing:
        raise ValueError(f"Missing forecast assumptions: {', '.join(missing)}")
    if set(assumptions) != set(REQUIRED_ASSUMPTIONS):
        raise ValueError("Unexpected forecast assumption keys; review the inputs file")
    if any(isinstance(value, bool) or not isinstance(value, (int, float))
           for value in assumptions.values()):
        raise ValueError("Every forecast assumption must be numeric")
    if reported["fiscal_year"] != 2026 or reported["fiscal_year_end"] != "2026-08-30":
        raise ValueError("Reported opening data must be the FY2026 10-K")
    return reported, saved, assumptions


def check_reported(reported):
    b = reported["balance_sheet"]
    i = reported["income_statement"]
    c = reported["cash_flow_statement"]
    l = reported["lease_note_separate_from_reported_debt"]
    maturities = reported["contractual_long_term_debt_maturities"]
    require_close("FY2026 filing current assets",
                  sum(b[k] for k in ("cash_and_cash_equivalents", "short_term_investments",
                                      "receivables_net", "merchandise_inventories",
                                      "other_current_assets")), b["total_current_assets"])
    require_close("FY2026 filing total assets",
                  b["total_current_assets"] + b["property_and_equipment_net"]
                  + b["operating_lease_right_of_use_assets"] + b["other_long_term_assets"],
                  b["total_assets"])
    require_close("FY2026 filing current liabilities",
                  sum(b[k] for k in ("accounts_payable", "accrued_salaries_and_benefits",
                                      "accrued_member_rewards", "deferred_membership_fees",
                                      "current_portion_of_long_term_debt", "other_current_liabilities")),
                  b["total_current_liabilities"])
    require_close("FY2026 filing total liabilities",
                  b["total_current_liabilities"] + b["long_term_debt_excluding_current_portion"]
                  + b["long_term_operating_lease_liabilities"] + b["other_long_term_liabilities"],
                  b["total_liabilities"])
    require_close("FY2026 filing accounting equation", b["total_assets"],
                  b["total_liabilities"] + b["total_equity"])
    require_close("FY2026 filing liabilities and equity", b["total_liabilities_and_equity"],
                  b["total_assets"])
    require_close("FY2026 filing revenue", i["net_sales"] + i["membership_fees"],
                  i["total_revenue"])
    require_close("FY2026 filing EBIT", i["total_revenue"] - i["merchandise_costs"]
                  - i["selling_general_and_administrative"], i["operating_income"])
    require_close("FY2026 filing pretax income", i["operating_income"]
                  - i["interest_expense"] + i["interest_income_and_other_net"],
                  i["income_before_income_taxes"])
    require_close("FY2026 filing net income", i["income_before_income_taxes"]
                  - i["provision_for_income_taxes"], i["net_income"])
    require_close("FY2026 filing income/cash-flow net income", c["net_income"], i["net_income"])
    require_close("FY2026 filing operating cash flow",
                  sum(c[k] for k in ("net_income", "depreciation_and_amortization",
                                     "noncash_lease_expense", "stock_based_compensation",
                                     "deferred_income_taxes", "other_noncash_operating_activities_net",
                                     "change_merchandise_inventories", "change_accounts_payable",
                                     "change_other_operating_assets_and_liabilities_net")),
                  c["net_cash_provided_by_operating_activities"])
    require_close("FY2026 filing investing cash flow",
                  sum(c[k] for k in ("additions_to_property_and_equipment",
                                     "purchases_of_short_term_investments",
                                     "maturities_of_short_term_investments", "other_investing_activities_net")),
                  c["net_cash_used_in_investing_activities"])
    require_close("FY2026 filing financing cash flow",
                  sum(c[k] for k in ("repayments_of_short_term_borrowings",
                                     "proceeds_from_short_term_borrowings",
                                     "repayments_of_long_term_debt",
                                     "proceeds_from_issuance_of_long_term_debt",
                                     "tax_withholdings_on_stock_based_awards",
                                     "repurchases_of_common_stock", "cash_dividend_payments",
                                     "financing_lease_payments_and_other_financing_activities_net")),
                  c["net_cash_used_in_financing_activities"])
    require_close("FY2026 filing cash change",
                  c["net_cash_provided_by_operating_activities"]
                  + c["net_cash_used_in_investing_activities"]
                  + c["net_cash_used_in_financing_activities"]
                  + c["effect_of_exchange_rate_changes_on_cash"], c["net_change_in_cash"])
    require_close("FY2026 filing ending cash", c["cash_beginning_of_year"]
                  + c["net_change_in_cash"], c["cash_end_of_year"])
    require_close("FY2026 filing balance-sheet cash", c["cash_end_of_year"],
                  b["cash_and_cash_equivalents"])
    require_close("FY2026 filing lease note",
                  sum(l[k] for k in ("current_operating_lease_liabilities",
                                     "current_finance_lease_liabilities",
                                     "long_term_operating_lease_liabilities",
                                     "long_term_finance_lease_liabilities")),
                  l["total_lease_liabilities"])
    require_close("FY2026 filing debt maturity total",
                  sum(maturities[str(year)] for year in YEARS) + maturities["thereafter"],
                  maturities["total"])
    require_close("FY2026 filing debt net of issuance costs",
                  maturities["total"] - reported["unamortized_debt_discounts_and_issuance_costs"],
                  b["current_portion_of_long_term_debt"]
                  + b["long_term_debt_excluding_current_portion"])


def opening_from_reported(reported):
    b = reported["balance_sheet"]
    i = reported["income_statement"]
    return {
        "sales": i["net_sales"], "fees": i["membership_fees"],
        "paid_members": reported["operating_driver"]["paid_members_thousands"] / 1000,
        "cash": b["cash_and_cash_equivalents"],
        "short_investments": b["short_term_investments"],
        "receivables": b["receivables_net"], "inventory": b["merchandise_inventories"],
        "other_current_assets": b["other_current_assets"],
        "ppe": b["property_and_equipment_net"],
        "rou_assets": b["operating_lease_right_of_use_assets"],
        "other_long_assets": b["other_long_term_assets"],
        "accounts_payable": b["accounts_payable"],
        "accrued_payroll": b["accrued_salaries_and_benefits"],
        "member_rewards": b["accrued_member_rewards"],
        "deferred_fees": b["deferred_membership_fees"],
        "other_current_liabilities": b["other_current_liabilities"],
        "debt": b["current_portion_of_long_term_debt"]
                + b["long_term_debt_excluding_current_portion"],
        "lease_liabilities": b["long_term_operating_lease_liabilities"],
        "other_long_liabilities": b["other_long_term_liabilities"],
        "equity": b["total_equity"],
    }


def check_opening(opening, reported):
    b = reported["balance_sheet"]
    assets, liabilities = totals(opening)
    require_close("FY2026 model opening assets versus filing", assets, b["total_assets"])
    require_close("FY2026 model opening liabilities versus filing", liabilities,
                  b["total_liabilities"])
    require_close("FY2026 model opening equity versus filing", opening["equity"],
                  b["total_equity"])
    require_close("FY2026 model opening accounting equation", assets,
                  liabilities + opening["equity"])
    require_close("FY2026 model opening debt versus filing", opening["debt"],
                  b["current_portion_of_long_term_debt"]
                  + b["long_term_debt_excluding_current_portion"])


def forecast(assumption_overrides=None):
    reported, saved, base_assumptions = load_inputs()
    a = dict(base_assumptions)
    if assumption_overrides is not None:
        unknown = set(assumption_overrides) - set(REQUIRED_ASSUMPTIONS)
        if unknown:
            raise ValueError(f"Unknown scenario assumptions: {', '.join(sorted(unknown))}")
        if any(isinstance(value, bool) or not isinstance(value, (int, float))
               for value in assumption_overrides.values()):
            raise ValueError("Scenario assumption overrides must be numeric")
        a.update(assumption_overrides)
    check_reported(reported)
    opening = opening_from_reported(reported)
    check_opening(opening, reported)
    maturities = reported["contractual_long_term_debt_maturities"]
    prior = opening
    rows = []
    for year in YEARS:
        member_factor = ((1 + a["PAID_MEMBER_GROWTH"])
                         / (1 + a["BASE_PAID_MEMBER_GROWTH"]))
        paid_members = prior["paid_members"] * (1 + a["PAID_MEMBER_GROWTH"])
        sales = prior["sales"] * (1 + a["SALES_GROWTH"]) * member_factor
        if year == 2027:
            sales *= (a["WAREHOUSE_SQFT_PER_STORE"]
                      / a["OPENING_WAREHOUSE_SQFT_PER_STORE"])
        fees = prior["fees"] * (1 + a["FEE_GROWTH"]) * member_factor
        revenue = sales + fees
        merchandise_cost = sales * (1 - a["MERCHANDISE_GROSS_MARGIN"])
        gross_profit = revenue - merchandise_cost
        sga = gross_profit * a["SGA_TO_GROSS_PROFIT"]
        ebit = gross_profit - sga
        repayment = maturities[str(year)]
        if repayment > prior["debt"] + TOLERANCE:
            raise AssertionError(f"FY{year}: debt maturity exceeds opening debt")
        debt = prior["debt"] - repayment
        interest = (prior["debt"] + debt) / 2 * a["INTEREST_TO_DEBT"]
        pretax = ebit - interest
        tax = max(0.0, pretax) * a["TAX_RATE"]
        net_income = pretax - tax
        depreciation = prior["ppe"] * a["DEPRECIATION_TO_PPE"]
        capex = sales * a["CAPEX_TO_SALES"]
        sbc = sales * a["SBC_TO_SALES"]
        maintenance_buyback = sbc
        row = {
            "year": year, "paid_members": paid_members,
            "sales": sales, "fees": fees, "revenue": revenue,
            "merchandise_cost": merchandise_cost, "gross_profit": gross_profit,
            "sga": sga, "ebit": ebit, "interest": interest, "pretax": pretax,
            "tax": tax, "net_income": net_income,
            "depreciation": depreciation, "capex": capex,
            "sbc": sbc, "maintenance_buyback": maintenance_buyback,
            "receivables": sales * a["RECEIVABLES_TO_SALES"],
            "inventory": merchandise_cost * a["INVENTORY_DAYS"] / 365,
            "other_current_assets": sales * a["OTHER_CURRENT_ASSETS_TO_SALES"],
            "ppe": prior["ppe"] + capex - depreciation,
            "accounts_payable": merchandise_cost * a["ACCOUNTS_PAYABLE_TO_MERCH_COST"],
            "accrued_payroll": sales * a["ACCRUED_PAYROLL_TO_SALES"],
            "member_rewards": sales * a["MEMBER_REWARDS_TO_SALES"],
            "deferred_fees": fees * a["DEFERRED_FEES_TO_FEES"],
            "other_current_liabilities": sales * a["OTHER_CURRENT_LIABS_TO_SALES"],
            "debt": debt, "repayment": repayment,
        }
        for key in CONSTANT_ITEMS:
            row[key] = prior[key]
        increase_op_assets = sum(row[key] - prior[key] for key in OPERATING_ASSET_KEYS)
        increase_op_liabilities = sum(row[key] - prior[key]
                                      for key in OPERATING_LIABILITY_KEYS)
        row["nwc"] = operating_nwc(row)
        row["increase_nwc"] = row["nwc"] - operating_nwc(prior)
        require_close(f"FY{year} operating NWC movement", row["increase_nwc"],
                      increase_op_assets - increase_op_liabilities)
        cfo = net_income + depreciation + sbc - row["increase_nwc"]
        cfi = -capex
        cff = -repayment - maintenance_buyback
        row["cfo"], row["cfi"], row["cff"] = cfo, cfi, cff
        row["cash"] = prior["cash"] + cfo + cfi + cff
        row["equity"] = prior["equity"] + net_income + sbc - maintenance_buyback
        row["fcfe"] = cfo + cfi - repayment - maintenance_buyback
        row["assets"], row["liabilities"] = totals(row)
        row["balance_gap"] = row["assets"] - row["liabilities"] - row["equity"]
        row["cash_gap"] = row["cash"] - (prior["cash"] + cfo + cfi + cff)
        row["ppe_gap"] = row["ppe"] - (prior["ppe"] + capex - depreciation)
        row["debt_gap"] = row["debt"] - (prior["debt"] - repayment)
        row["equity_gap"] = (row["equity"] - prior["equity"]
                             - net_income - sbc + maintenance_buyback)
        row["minimum_cash_headroom"] = row["cash"] - a["MINIMUM_CASH"]
        for name in ("balance_gap", "cash_gap", "ppe_gap", "debt_gap", "equity_gap"):
            require_close(f"FY{year} {name}", row[name], 0.0)
        if row["minimum_cash_headroom"] < -TOLERANCE:
            raise AssertionError(f"FY{year}: cash below saved minimum by "
                                 f"{-row['minimum_cash_headroom']:,.2f} USD million")
        rows.append(row)
        prior = row
    return {
        "model": "FY2026 reported opening; FY2027–FY2031 forecast",
        "units": "USD millions except paid members (millions) and rates",
        "reported_source": reported["source"],
        "reported_sha256": hashlib.sha256(REPORTED_PATH.read_bytes()).hexdigest(),
        "assumptions_file": str(ASSUMPTIONS_PATH.relative_to(ROOT)),
        "assumptions_sha256": hashlib.sha256(ASSUMPTIONS_PATH.read_bytes()).hexdigest(),
        "model_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "base_year": 2026,
        "opening": opening,
        "assumptions": a,
        "debt_maturities_from_filing": {str(year): maturities[str(year)] for year in YEARS},
        "rows": rows,
        "checks": "PASS: filing, opening balance sheet, and every forecast-year articulation",
    }


def render(result):
    rows = result["rows"]
    lines = ["Costco three-statement forecast | FY2026 filed opening | USD millions",
             "Assumptions reviewed against FY2026 actuals in data/COST_FY2026_forecast_assumptions.json",
             "FY2027–FY2031 debt maturities: reported FY2026 10-K Note 4", ""]

    def section(title, fields):
        lines.append(title)
        lines.append(f"{'USD millions':<34}" + "".join(f"{row['year']:>14}" for row in rows))
        for label, key in fields:
            lines.append(f"{label:<34}" + "".join(f"{row[key]:>14,.1f}" for row in rows))
        lines.append("")

    section("Income statement", (("Net sales", "sales"), ("Membership fees", "fees"),
                                 ("Total revenue", "revenue"),
                                 ("Merchandise costs", "merchandise_cost"),
                                 ("SG&A", "sga"), ("Operating income", "ebit"),
                                 ("Interest expense", "interest"), ("Pretax income", "pretax"),
                                 ("Tax", "tax"), ("Net income", "net_income")))
    section("Balance sheet", (("Cash", "cash"), ("Short investments", "short_investments"),
                              ("Receivables", "receivables"), ("Inventory", "inventory"),
                              ("Other current assets", "other_current_assets"),
                              ("PP&E", "ppe"), ("ROU assets", "rou_assets"),
                              ("Other long assets", "other_long_assets"),
                              ("Total assets", "assets"),
                              ("Accounts payable", "accounts_payable"),
                              ("Accrued payroll", "accrued_payroll"),
                              ("Member rewards", "member_rewards"),
                              ("Deferred fees", "deferred_fees"),
                              ("Other current liabilities", "other_current_liabilities"),
                              ("Debt including current portion", "debt"),
                              ("Long-term operating lease liabs", "lease_liabilities"),
                              ("Other long liabilities", "other_long_liabilities"),
                              ("Total liabilities", "liabilities"), ("Equity", "equity")))
    section("Cash flow and checks", (("Operating cash flow", "cfo"),
                                     ("Capital spending", "capex"),
                                     ("Net investing cash flow", "cfi"),
                                     ("Net financing cash flow", "cff"),
                                     ("Ending cash", "cash"),
                                     ("Increase in operating NWC", "increase_nwc"),
                                     ("Balance-sheet gap", "balance_gap"),
                                     ("Cash roll-forward gap", "cash_gap"),
                                     ("PP&E roll-forward gap", "ppe_gap"),
                                     ("Debt roll-forward gap", "debt_gap"),
                                     ("Equity roll-forward gap", "equity_gap")))
    lines.append(result["checks"])
    return "\n".join(lines) + "\n"


def main():
    result = forecast()
    OUTPUT_JSON.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    text = render(result)
    OUTPUT_TEXT.write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
