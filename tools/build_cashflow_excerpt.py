"""Build the 10-K excerpt the AI component will read, with exact filing wording.

    python tools/build_cashflow_excerpt.py

Copies whole lines verbatim from project1/data/COST_2026_10-K.md between exact
full-line anchors. "Table of Contents" headers and printed page numbers are
dropped; where a passage crosses a page, a [10-K page N] marker is inserted.
Section headings (## ...) are editorial and name each passage's source.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "project1" / "data" / "COST_2026_10-K.md"
OUT = ROOT / "project1" / "data" / "COST_2026_10-K_cashflow_excerpt.md"
URL = "https://www.sec.gov/Archives/edgar/data/909832/000090983226000093/cost-20260830.htm"

# (heading, source description, start line, end line [exclusive; None = start only],
#  anchor that must precede start, or None)
SECTIONS = [
    ("Consolidated Statements of Cash Flows", "Item 8",
     "CONSOLIDATED STATEMENTS OF CASH FLOWS", "The accompanying notes are an integral part of these consolidated financial statements.", None, True),
    ("Liquidity and Capital Resources", "Item 7, MD&A",
     "LIQUIDITY AND CAPITAL RESOURCES", "Critical Accounting Estimates", None, False),
    ("Tariff Impacts (one-time item)", "Item 7, MD&A, Highlights",
     "Tariff Impacts", "25", None, False),
    ("Gross Margin (includes tariff-refund effect)", "Item 7, MD&A",
     "Gross Margin", "Selling, General and Administrative Expenses", "Tariff Impacts", False),
    ("Provision for Income Taxes (discrete items)", "Item 7, MD&A",
     "Provision for Income Taxes", "LIQUIDITY AND CAPITAL RESOURCES", None, False),
    ("Merchandise Inventories (working capital)", "Item 8, Note 1—Summary of Significant Accounting Policies",
     "Merchandise Inventories", "Property and Equipment, Net", "NOTES TO CONSOLIDATED FINANCIAL STATEMENTS", False),
    ("Property and Equipment, Net (capital expenditures)", "Item 8, Note 1—Summary of Significant Accounting Policies",
     "Property and Equipment, Net", "Leases", "NOTES TO CONSOLIDATED FINANCIAL STATEMENTS", False),
    ("Dividends (2024 special dividend)", "Item 8, Note 6—Equity",
     "Dividends", "Stock Repurchase Programs", "Note 6—Equity", False),
    ("Effective tax rate items (non-recurring)", "Item 8, Note 8—Taxes",
     "The Company's effective tax rate in 2026, 2025, and 2024", None, None, False),
    ("IEEPA tariff-refund class actions", "Item 8, Note 10—Commitments and Contingencies",
     "In March 2026, four class actions", None, None, False),
    ("Segment capital expenditures (additions to property and equipment)", "Item 8, Note 11—Segment Reporting",
     "The following table provides depreciation and amortization and other asset related information", "Disaggregated Revenue", None, False),
]


def paged_lines(text: str):
    """(page, line) for every filing text line, skipping markdown scaffolding."""
    page, out, in_block = None, [], False
    for line in text.splitlines():
        if line.startswith("## 10-K page "):
            page = int(line.split()[-1])
        elif line.startswith("```"):
            in_block = not in_block
        elif in_block:
            out.append((page, line))
    return out


def find(lines, prefix, start=0):
    for i in range(start, len(lines)):
        if lines[i][1].startswith(prefix):
            return i
    sys.exit(f"anchor not found: {prefix!r}")


def main():
    lines = paged_lines(SRC.read_text(encoding="utf-8"))
    parts = ["# Costco FY2026 Form 10-K — cash flow excerpt for the AI component [^education]", "",
             f"Source: [SEC EDGAR filing]({URL}), via `COST_2026_10-K.md`. "
             "Filing text is copied verbatim, line for line. Headings beginning `##` are editorial labels "
             "naming where each passage comes from; `[10-K page N]` marks a page turn. "
             "Dollar amounts are in millions unless the filing says otherwise.", ""]
    for heading, where, start, end, after, include_title in SECTIONS:
        i = find(lines, start, find(lines, after) if after else 0)
        if include_title and i > 0 and lines[i - 1][1] == "COSTCO WHOLESALE CORPORATION":
            i -= 1
        j = (find(lines, end, i + 1) + (1 if include_title else 0)) if end else i + 1
        chunk = lines[i:j]
        pages = sorted({p for p, _ in chunk})
        span = f"p. {pages[0]}" if len(pages) == 1 else f"pp. {pages[0]}–{pages[-1]}"
        parts += [f"## {heading}", "", f"*{where}, printed {span}.*", "", "```text"]
        current = chunk[0][0]
        for page, line in chunk:
            if line == "Table of Contents" or line == str(page):
                continue
            if page != current:
                parts.append(f"[10-K page {page}]")
                current = page
            parts.append(line)
        parts += ["```", ""]
    parts += ["[^education]: Editor’s note, separate from Costco’s filing: This Markdown copy is for "
              "educational use only and is not investment advice."]
    OUT.write_text("\n".join(parts) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(SECTIONS)} sections")


if __name__ == "__main__":
    main()
