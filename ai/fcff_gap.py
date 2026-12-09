"""AI component: find filing items that could explain the FCFF discontinuity.

FY2026 actual FCFF (from the 10-K cash flow statement) is well above the model's
FY2027 forecast FCFF. The model reads the verbatim 10-K excerpt and lists
candidate items; a deterministic guard verifies every quote, number and page
against the excerpt; code (never the model) does all arithmetic.

    python ai/fcff_gap.py        # one guarded run; saves to records/ai_runs/

Entry point for the system: run_fcff_gap_review(). Model: gemma4:26b-a4b on
Purdue GenAI Studio. The API key is read from GENAI_API_KEY and never printed.
"""

import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from ai_smoke_test import api_key, tls_context  # noqa: E402

URL = "https://genai.rcac.purdue.edu/api/chat/completions"
MODEL = "gemma4:26b-a4b"
EXCERPT = ROOT / "project1" / "data" / "COST_2026_10-K_cashflow_excerpt.md"
REPORTED = ROOT / "project1" / "data" / "COST_FY2026_reported_inputs.json"
DCF_OUTPUT = ROOT / "project1" / "outputs" / "fcff_dcf_output.txt"
RUNS = ROOT / "records" / "ai_runs"

CATEGORIES = ("one_off", "working_capital_timing", "capex_timing", "tax", "other")
DIRECTIONS = ("raises_fy2026", "lowers_fy2026")
ITEM_KEYS = {"category", "direction", "amount_usd_millions", "quote", "page"}
MAX_QUOTE_WORDS = 30
MAX_ATTEMPTS = 3            # first try plus at most two retries
MIN_SECONDS_BETWEEN = 3.0   # 20 requests per minute
NULL_WAIT_SECONDS = 60

# Same token pattern as unsupported_numbers() in Lab 19's edgar.py.
NUMBER = re.compile(r"(?<![A-Za-z0-9])[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?%?(?![A-Za-z0-9])")


# ---------- inputs ----------

def excerpt_pages(markdown: str) -> dict[int, str]:
    """Filing text in the excerpt, keyed by printed page (headings excluded)."""
    pages, current, in_block = {}, None, False
    for line in markdown.splitlines():
        heading_page = re.match(r"\*.*printed pp?\. (\d+)", line)
        marker = re.fullmatch(r"\[10-K page (\d+)\]", line)
        if heading_page and not in_block:
            current = int(heading_page.group(1))
        elif line.startswith("```"):
            in_block = not in_block
        elif in_block and marker:
            current = int(marker.group(1))
        elif in_block:
            pages[current] = pages.get(current, "") + line + "\n"
    return pages


def fcff_figures() -> dict:
    """FY2026 actual FCFF from reported cash flows; FY2027 forecast FCFF from the saved DCF output."""
    r = json.loads(REPORTED.read_text())
    cf, inc = r["cash_flow_statement"], r["income_statement"]
    tax_rate = inc["provision_for_income_taxes"] / inc["income_before_income_taxes"]
    actual = (cf["net_cash_provided_by_operating_activities"]
              + inc["interest_expense"] * (1 - tax_rate)
              + cf["additions_to_property_and_equipment"])
    forecast = float(re.search(r"FY2027\n(?:.*\n)*?\s+= FCFF\s+([\d,.]+)",
                               DCF_OUTPUT.read_text()).group(1).replace(",", ""))
    return {"fy2026_actual_fcff": round(actual, 2), "fy2027_forecast_fcff": forecast,
            "gap": round(actual - forecast, 2)}


def build_messages(excerpt: str) -> list[dict]:
    rules = f"""You review a 10-K excerpt for an analyst. Costco's FY2026 actual free cash flow to the firm is higher than a model's FY2027 forecast. List items in the excerpt that could explain why FY2026 was unusually high (or, where relevant, unusually low).

Return ONLY a JSON object of this exact form, with no other text:
{{"items": [{{"category": "...", "direction": "...", "amount_usd_millions": 0, "quote": "...", "page": 0}}]}}

Rules:
- category: one of {", ".join(CATEGORIES)}.
- direction: "raises_fy2026" if the item made FY2026 cash flow higher, "lowers_fy2026" if it made it lower.
- amount_usd_millions: the amount exactly as printed in the excerpt, as a plain number without $ or commas (write 1,153 or (1,153) as 1153), or null if no amount is printed for the item.
- quote: copy at most {MAX_QUOTE_WORDS} consecutive words EXACTLY from the excerpt, character for character. Do not paraphrase, shorten words, or join text from different lines.
- page: the printed 10-K page number shown in the section's "printed p." line or the nearest "[10-K page N]" marker above the quote.
- Do NOT add amounts together, compute the gap, or say how much of the gap is explained. Do not add any other keys."""
    return [{"role": "system", "content": rules},
            {"role": "user", "content": f"10-K excerpt:\n\n{excerpt}"}]


# ---------- guard ----------

def strip_fence(raw: str) -> str:
    m = re.fullmatch(r"\s*```(?:json)?\s*\n(.*)\n\s*```\s*", raw, re.S)
    return m.group(1) if m else raw


def amount_tokens(amount) -> set[str]:
    value = abs(amount)
    if float(value).is_integer():
        return {f"{int(value):,}", str(int(value))}
    return {f"{value:,}", f"{value}"}


def guard(raw: str | None, excerpt: str) -> dict:
    """Verify a raw model reply. Any failure rejects the whole output."""
    reasons = []
    if raw is None or not raw.strip():
        return {"passed": False, "reasons": ["null or empty model response"], "items": []}
    try:
        data = json.loads(strip_fence(raw))
    except json.JSONDecodeError as err:
        return {"passed": False, "reasons": [f"malformed JSON: {err.msg} (line {err.lineno})"], "items": []}
    if not isinstance(data, dict) or set(data) != {"items"} or not isinstance(data["items"], list):
        return {"passed": False, "reasons": ['schema: top level must be {"items": [...]} and nothing else'], "items": []}
    if not data["items"]:
        return {"passed": False, "reasons": ["schema: items list is empty"], "items": []}

    pages = excerpt_pages(excerpt)
    filing_text = "".join(pages.values())
    allowed_numbers = set(NUMBER.findall(filing_text))
    for n, item in enumerate(data["items"], 1):
        tag = f"item {n}"
        if not isinstance(item, dict) or set(item) != ITEM_KEYS:
            reasons.append(f"{tag}: schema: keys must be exactly {sorted(ITEM_KEYS)}")
            continue
        category, direction, amount, quote, page = (item[k] for k in
            ("category", "direction", "amount_usd_millions", "quote", "page"))
        if category not in CATEGORIES:
            reasons.append(f"{tag}: category {category!r} not in {list(CATEGORIES)}")
        if direction not in DIRECTIONS:
            reasons.append(f"{tag}: direction {direction!r} not in {list(DIRECTIONS)}")
        if amount is not None and (isinstance(amount, bool) or not isinstance(amount, (int, float))):
            reasons.append(f"{tag}: amount_usd_millions must be a number or null")
            amount = None
        if not isinstance(quote, str) or not quote.strip():
            reasons.append(f"{tag}: quote must be non-empty text")
            quote = ""
        elif len(quote.split()) > MAX_QUOTE_WORDS:
            reasons.append(f"{tag}: quote has {len(quote.split())} words (max {MAX_QUOTE_WORDS})")
        if quote and quote not in filing_text:
            reasons.append(f"{tag}: quote is not a verbatim substring of the excerpt: {quote[:80]!r}")
        if isinstance(page, bool) or not isinstance(page, int) or page not in pages:
            reasons.append(f"{tag}: page {page!r} does not exist in the excerpt (pages {sorted(pages)})")
        elif quote and quote in filing_text and quote not in pages[page]:
            reasons.append(f"{tag}: quote is not on cited page {page}")
        if amount is not None and not amount_tokens(amount) & allowed_numbers:
            reasons.append(f"{tag}: amount {amount} does not appear in the excerpt")
        for token in NUMBER.findall(quote):
            if token not in allowed_numbers:
                reasons.append(f"{tag}: number {token} in quote does not appear in the excerpt")
    return {"passed": not reasons, "reasons": reasons,
            "items": data["items"] if not reasons else []}


# ---------- model call ----------

_last_request = [0.0]


def call_model(messages: list[dict]) -> str | None:
    """One chat completion. Returns the reply text, or None for a null/empty reply."""
    wait = MIN_SECONDS_BETWEEN - (time.monotonic() - _last_request[0])
    if wait > 0:
        time.sleep(wait)
    _last_request[0] = time.monotonic()
    body = json.dumps({"model": MODEL, "messages": messages, "stream": False,
                       "temperature": 0}).encode()
    request = urllib.request.Request(URL, data=body, method="POST", headers={
        "Authorization": f"Bearer {api_key()}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=300, context=tls_context()) as response:
            raw = response.read()
    except urllib.error.HTTPError as err:
        return None if err.code >= 500 else f"HTTP {err.code}"
    except urllib.error.URLError:
        return None
    try:
        reply = json.loads(raw) if raw.strip() else None
    except json.JSONDecodeError:
        return None
    if not isinstance(reply, dict) or not reply.get("choices"):
        return None
    return (reply["choices"][0].get("message") or {}).get("content")


# ---------- arithmetic (code only) ----------

ADJUSTMENTS = ROOT / "records" / "analyst_adjustments.json"
ASSUMPTIONS = ROOT / "project1" / "data" / "COST_FY2026_forecast_assumptions.json"


def load_adjustments(path: Path = ADJUSTMENTS) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))["adjustments"] if path.exists() else []


def provision_vs_forecast_rate() -> float:
    """(forecast tax rate x FY2026 pretax income) - FY2026 tax provision, from the saved inputs."""
    income = json.loads(REPORTED.read_text())["income_statement"]
    rate = json.loads(ASSUMPTIONS.read_text())["base_assumptions"]["TAX_RATE"]
    return round(rate * income["income_before_income_taxes"] - income["provision_for_income_taxes"], 2)


METHODS = {"provision_vs_forecast_rate": provision_vs_forecast_rate}


def apply_adjustments(items: list[dict], adjustments: list[dict]) -> tuple[list[dict], list[dict]]:
    """Return adjusted copies of the items and a record of each change. Inputs are not modified.
    Each adjustment must match exactly one item, at its recorded AI amount; each item is adjusted at most once."""
    adjusted, applied, touched = [dict(i) for i in items], [], set()
    for adj in adjustments:
        target = adj["target"]
        matches = [n for n, i in enumerate(items) if i["category"] == target["category"]]
        if len(matches) != 1:
            raise ValueError(f"Adjustment {adj['id']!r}: expected exactly one verified AI item with category "
                             f"{target['category']!r}, found {len(matches)}")
        n = matches[0]
        if items[n]["amount_usd_millions"] != target["expected_ai_amount_usd_millions"]:
            raise ValueError(f"Adjustment {adj['id']!r}: AI item amount is {items[n]['amount_usd_millions']!r}, "
                             f"recorded target is {target['expected_ai_amount_usd_millions']!r}")
        if n in touched:
            raise ValueError(f"Adjustment {adj['id']!r}: item already adjusted")
        if adj["method"] not in METHODS:
            raise ValueError(f"Adjustment {adj['id']!r}: unknown method {adj['method']!r}")
        touched.add(n)
        new_amount = METHODS[adj["method"]]()
        adjusted[n]["amount_usd_millions"] = new_amount
        applied.append({"id": adj["id"], "category": target["category"], "quote": items[n]["quote"],
                        "page": items[n]["page"], "original_ai_amount": items[n]["amount_usd_millions"],
                        "adjusted_amount": new_amount, "method": adj["method"], "reason": adj["reason"],
                        "reviewer": adj["reviewer"], "date": adj["date"]})
    return adjusted, applied


def totals(items: list[dict], gap: float) -> dict:
    by_category = {}
    for item in items:
        if item["amount_usd_millions"] is None:
            continue
        sign = 1 if item["direction"] == "raises_fy2026" else -1
        row = by_category.setdefault(item["category"], {"raises_fy2026": 0.0, "lowers_fy2026": 0.0, "net": 0.0})
        row[item["direction"]] = round(row[item["direction"]] + abs(item["amount_usd_millions"]), 2)
        row["net"] = round(row["net"] + sign * abs(item["amount_usd_millions"]), 2)
    explained = round(sum(r["net"] for r in by_category.values()), 2)
    return {"by_category": by_category, "explained_net": explained, "unexplained": round(gap - explained, 2)}


def reconcile(guard_result: dict, figures: dict, adjustments: list[dict] | None = None) -> dict:
    """Sum verified amounts by category, before and after recorded analyst adjustments.
    Never declares the gap resolved."""
    if not guard_result["passed"]:
        return dict(figures, status="UNRECONCILED: AI evidence rejected by guard; no items verified",
                    by_category={}, explained_net=0.0, unexplained=figures["gap"], adjustments_applied=[],
                    adjustments_note="not applied: no guard-verified items")
    before = totals(guard_result["items"], figures["gap"])
    adjusted_items, applied = apply_adjustments(guard_result["items"], adjustments or [])
    after = totals(adjusted_items, figures["gap"])
    status = (f"OPEN: guard-verified candidate items net to {before['explained_net']:,.2f}; "
              f"{before['unexplained']:,.2f} of the {figures['gap']:,.2f} gap is not accounted for by them.")
    for a in applied:
        status += (f" Analyst adjustment ({a['reviewer']}, {a['date']}): {a['category']} item "
                   f"{a['original_ai_amount']:,.2f} -> {a['adjusted_amount']:,.2f} ({a['method']}). "
                   f"Reason: {a['reason']}")
    if applied:
        status += (f" After adjustment: items net to {after['explained_net']:,.2f}; "
                   f"{after['unexplained']:,.2f} not accounted for.")
    status += " Candidate amounts may overlap and need analyst review; the gap is not resolved."
    return dict(figures, **before, adjustments_applied=applied,
                adjusted={**after, "items": adjusted_items} if applied else None, status=status)


class GuardRejected(Exception):
    """The saved raw model output no longer passes the guard."""


def reconcile_saved_run(stamp: str, runs_dir: Path = RUNS) -> dict:
    """Re-reconcile a saved run with current adjustments. No model call.
    Re-runs guard() on the saved raw output of the run's last attempt against the current
    excerpt every time, and raises GuardRejected if it fails; the saved guard file is not trusted.
    Writes <stamp>_reconciliation.json; never modifies the saved raw, guard or summary files."""
    raws = sorted(runs_dir.glob(f"{stamp}_attempt*_raw.txt"))
    if not raws:
        raise FileNotFoundError(f"No saved raw output for run {stamp} in {runs_dir}")
    raw_file = raws[-1]
    raw = raw_file.read_text(encoding="utf-8")
    excerpt = EXCERPT.read_text(encoding="utf-8")
    guard_result = guard(None if raw.strip() == "null" else raw, excerpt)
    if not guard_result["passed"]:
        raise GuardRejected(f"Guard re-run rejected {raw_file.name} against the current excerpt: "
                            + "; ".join(guard_result["reasons"]))
    result = reconcile(guard_result, fcff_figures(), load_adjustments())
    guard_file = raw_file.name.replace("_raw.txt", "_guard.json")
    (runs_dir / f"{stamp}_reconciliation.json").write_text(json.dumps(
        dict(result, run=stamp, source_guard_file=guard_file), indent=2) + "\n", encoding="utf-8")
    return dict(result, verified_items=guard_result["items"], source_guard_file=guard_file,
                guard_rerun=f"guard re-run on {raw_file.name} against the current excerpt: PASSED")


# ---------- run ----------

def run_fcff_gap_review(call=call_model, runs_dir: Path = RUNS, adjustments: list[dict] | None = None) -> dict:
    """Guarded AI review of the FCFF gap. Saves every raw reply and guard result."""
    excerpt = EXCERPT.read_text(encoding="utf-8")
    messages = build_messages(excerpt)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    runs_dir.mkdir(parents=True, exist_ok=True)
    result = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        raw = call(messages)
        result = guard(raw, excerpt)
        prefix = runs_dir / f"{stamp}_attempt{attempt}"
        prefix.with_name(prefix.name + "_raw.txt").write_text("null\n" if raw is None else raw, encoding="utf-8")
        prefix.with_name(prefix.name + "_guard.json").write_text(json.dumps(
            dict(result, model=MODEL, attempt=attempt), indent=2) + "\n", encoding="utf-8")
        if result["passed"]:
            break
        if raw is None and attempt < MAX_ATTEMPTS and call is call_model:
            time.sleep(NULL_WAIT_SECONDS)
    adjustments = load_adjustments() if adjustments is None else adjustments
    summary = dict(reconcile(result, fcff_figures(), adjustments), model=MODEL, attempts=attempt,
                   guard_passed=result["passed"], guard_reasons=result["reasons"],
                   verified_items=result["items"], run=stamp)
    (runs_dir / f"{stamp}_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main():
    summary = run_fcff_gap_review()
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
