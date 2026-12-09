"""Check COST_FY2026_reported_inputs.json figures against the converted 10-K text.

    python tools/check_10k_figures.py

Each number is formatted the way the filing prints it (thousands commas,
negatives in parentheses) and searched for on the printed page its source
locator cites; fields without a cited page are searched across the document.
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "project1" / "data"


def pages(markdown: str) -> dict:
    out, current = {}, None
    for line in markdown.splitlines():
        m = re.match(r"## 10-K page (\d+)$", line)
        if m:
            current = int(m.group(1))
            out[current] = ""
        elif current is not None:
            out[current] += line + "\n"
    return out


def spellings(key: str, value) -> list[str]:
    """How the filing would print this value."""
    if isinstance(value, float):
        return [f"{value:.2f}"]
    if key.endswith("_thousands") and key.startswith("paid_members"):
        return [f"{value:,}", f"{value / 1000:.1f}"]
    if key == "shares_outstanding_at_fiscal_year_end":
        return [f"{value // 1000:,}"]  # equity statement prints thousands
    if value < 0:
        return [f"({-value:,})"]
    if value == 0:
        return ["—"]
    return [f"{value:,}"]


def main():
    reported = json.loads((DATA / "COST_FY2026_reported_inputs.json").read_text())
    text = (DATA / "COST_2026_10-K.md").read_text()
    by_page = pages(text)
    locators = reported["source_locators"]
    rows, missing = [], []
    for section, fields in reported.items():
        if section in ("source_locators", "fiscal_year"):
            continue  # locators are text; fiscal_year is metadata, checked on the cover
        if not isinstance(fields, dict):
            fields = {section: fields} if isinstance(fields, (int, float)) and not isinstance(fields, bool) else {}
        cited = re.search(r"printed page (\d+)", locators.get(section, ""))
        haystack, where = ((by_page.get(int(cited.group(1)), ""), f"p. {cited.group(1)}")
                           if cited else (text, "whole document"))
        for key, value in fields.items():
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                continue
            forms = spellings(key, value)
            pattern = "|".join(rf"(?<![\d,.]){re.escape(f)}(?![\d,])" for f in forms)
            found = bool(re.search(pattern, haystack))
            note = where
            if not found and cited:
                elsewhere = [n for n, body in by_page.items() if re.search(pattern, body)]
                if elsewhere:
                    found, note = True, f"not on cited p. {cited.group(1)}; found on p. {', '.join(map(str, elsewhere))}"
            rows.append((f"{section}.{key}" if section != key else key, value, " / ".join(forms), note, found))
            if not found:
                missing.append(rows[-1])
    for name, value, forms, where, found in rows:
        print(f"{'FOUND  ' if found else 'MISSING'} {name} = {value}  [{forms}; {where}]")
    fy = "For the fiscal year ended August 30, 2026" in text
    print(f"{'FOUND  ' if fy else 'MISSING'} cover: 'For the fiscal year ended August 30, 2026'")
    print(f"\n{len(rows) - len(missing)} of {len(rows)} figures found as printed.")


if __name__ == "__main__":
    main()
