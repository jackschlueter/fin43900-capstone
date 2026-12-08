"""COST and BJ enterprise-value and earnings multiples from dated inputs."""

import json
import math
import sys
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
INPUT_PATH = ROOT / "data" / "multiples_inputs.json"
OUTPUT_PATH = ROOT / "outputs" / "ev_multiples_output.txt"
COMPANIES = ("COST", "BJ")
FIELDS = (
    "share_price", "shares_outstanding", "total_debt", "cash_and_equivalents",
    "operating_income", "depreciation_and_amortization", "diluted_eps",
    "fiscal_period_end",
)


class MissingInputsError(Exception):
    pass


def definitions():
    return [
        "EV multiples | COST and BJ",
        "Amounts: USD millions except price and diluted EPS (USD/share); shares in millions.",
        "Debt excludes lease liabilities for both companies, matching the DCF debt bridge.",
        "Cash means all cash and cash equivalents for this multiples comparison.",
        "",
        "Definitions",
        "Measure       Formula",
        "Market cap    Share price × shares outstanding",
        "EV            Market cap + total debt − cash and equivalents (leases excluded)",
        "EBITDA        Operating income (EBIT) + depreciation and amortization",
        "EV/EBITDA     EV ÷ EBITDA",
        "P/E           Share price ÷ diluted EPS",
        "COST EV/share BJ EV/EBITDA × COST EBITDA − COST debt + COST cash, all ÷ COST shares",
        "COST P/E/share BJ P/E × COST diluted EPS",
        "",
    ]


def read_inputs():
    data = json.loads(INPUT_PATH.read_text())
    missing = []
    values = {}
    for company in COMPANIES:
        company_data = data.get(company)
        if not isinstance(company_data, dict):
            missing.append(f"{company}: company block missing")
            continue
        values[company] = {}
        for field in FIELDS:
            entry = company_data.get(field)
            if not isinstance(entry, dict):
                missing.append(f"{company}.{field}: value, source, and as_of missing")
                continue
            empty = [key for key in ("value", "source", "as_of")
                     if entry.get(key) is None]
            if empty:
                missing.append(f"{company}.{field}: {', '.join(empty)}")
                continue
            value, source, as_of = entry["value"], entry["source"], entry["as_of"]
            if not isinstance(source, str) or not source.strip():
                raise ValueError(f"{company}.{field}.source must be nonempty text")
            if not isinstance(as_of, str):
                raise ValueError(f"{company}.{field}.as_of must be a YYYY-MM-DD date")
            try:
                date.fromisoformat(as_of)
            except ValueError as exc:
                raise ValueError(f"{company}.{field}.as_of must be a YYYY-MM-DD date") from exc
            if field == "fiscal_period_end":
                if not isinstance(value, str):
                    raise ValueError(f"{company}.{field}.value must be a YYYY-MM-DD date")
                try:
                    date.fromisoformat(value)
                except ValueError as exc:
                    raise ValueError(f"{company}.{field}.value must be a YYYY-MM-DD date") from exc
            else:
                if (isinstance(value, bool) or not isinstance(value, (int, float))
                        or not math.isfinite(value)):
                    raise ValueError(f"{company}.{field}.value must be a finite number")
                if value < 0 or (field in ("share_price", "shares_outstanding", "diluted_eps")
                                 and value == 0):
                    raise ValueError(f"{company}.{field}.value must be "
                                     f"{'positive' if field in ('share_price', 'shares_outstanding', 'diluted_eps') else 'nonnegative'}")
            values[company][field] = value
    return data, values, missing


def calculate(values):
    results = {}
    for company in COMPANIES:
        row = values[company]
        market_cap = row["share_price"] * row["shares_outstanding"]
        ev = market_cap + row["total_debt"] - row["cash_and_equivalents"]
        ebitda = row["operating_income"] + row["depreciation_and_amortization"]
        if ev <= 0 or ebitda <= 0:
            raise ValueError(f"{company} EV and EBITDA must be positive for EV/EBITDA")
        results[company] = {
            "market_cap": market_cap, "ev": ev, "ebitda": ebitda,
            "ev_ebitda": ev / ebitda,
            "pe": row["share_price"] / row["diluted_eps"],
        }
    return results


def run():
    lines = definitions()
    data, values, missing = read_inputs()
    if missing:
        lines += ["INPUTS REQUIRED: fill every value, source, and as_of field:"]
        lines += [f"  {item}" for item in missing]
        OUTPUT_PATH.write_text("\n".join(lines) + "\n")
        raise MissingInputsError(f"{len(missing)} COST/BJ input entries are incomplete")

    results = calculate(values)
    lines += ["Company calculations",
              f"{'Company':<9}{'Period end':>13}{'Price as of':>15}"
              f"{'Market cap':>17}{'EV':>17}{'EBITDA':>15}"
              f"{'EV/EBITDA':>14}{'P/E':>12}"]
    for company in COMPANIES:
        row = results[company]
        lines.append(f"{company:<9}{values[company]['fiscal_period_end']:>13}"
                     f"{data[company]['share_price']['as_of']:>15}"
                     f"{row['market_cap']:>17,.2f}{row['ev']:>17,.2f}"
                     f"{row['ebitda']:>15,.2f}{row['ev_ebitda']:>13,.2f}x"
                     f"{row['pe']:>11,.2f}x")

    cost, bj = values["COST"], results["BJ"]
    implied_ev = bj["ev_ebitda"] * results["COST"]["ebitda"]
    implied_equity = implied_ev - cost["total_debt"] + cost["cash_and_equivalents"]
    implied_ev_share = implied_equity / cost["shares_outstanding"]
    implied_pe_share = bj["pe"] * cost["diluted_eps"]
    lines += ["", "COST value implied by BJ",
              f"  BJ EV/EBITDA: {bj['ev_ebitda']:.2f}x",
              f"  COST implied EV: {implied_ev:,.2f} USD millions",
              f"  − COST debt: {cost['total_debt']:,.2f} USD millions",
              f"  + COST cash and equivalents: {cost['cash_and_equivalents']:,.2f} USD millions",
              f"  COST implied value/share from BJ EV/EBITDA: ${implied_ev_share:,.2f}",
              f"  BJ P/E: {bj['pe']:.2f}x",
              f"  COST implied value/share from BJ P/E: ${implied_pe_share:,.2f}",
              "PASS: all dated inputs present; EV and EBITDA positive"]
    OUTPUT_PATH.write_text("\n".join(lines) + "\n")
    return OUTPUT_PATH.read_text()


if __name__ == "__main__":
    try:
        print(run(), end="")
    except MissingInputsError as exc:
        print(f"STOP: {exc}. See {OUTPUT_PATH} for the missing fields.", file=sys.stderr)
        raise SystemExit(2) from None
