"""The one 10-year Treasury rate both halves of the system use.

Reads a single saved ALFRED DGS10 vintage and returns the latest observation
knowable on the decision date. Refuses a vintage published after the decision
date, a file whose fingerprint differs from the data card, or a malformed file.
"""

import csv
import hashlib
from datetime import date
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"

# SHA-256 fingerprints from data/dgs10-data-card.md.
VINTAGES = {
    "2026-10-31": "eed9d9104b3233c27518214c714bb37f8601c49b3e53d30ba87c617f5733325f",
    "2026-11-03": "c0d6dbc144980afc7b3eb25c9a583e9f2201688dd01aa184ed784dbbaea4c5a6",
}


def read_vintage(vintage: str) -> list[tuple[date, float]]:
    """Return (observation date, yield %) rows from one verified vintage file."""
    if vintage not in VINTAGES:
        raise ValueError(f"Unknown vintage {vintage}; bundled: {', '.join(VINTAGES)}")
    raw = (DATA / f"dgs10_{vintage}.csv").read_bytes()
    if hashlib.sha256(raw).hexdigest() != VINTAGES[vintage]:
        raise ValueError(f"dgs10_{vintage}.csv does not match its data-card fingerprint.")
    cutoff = date.fromisoformat(vintage)
    reader = csv.DictReader(raw.decode("utf-8-sig").splitlines())
    column = f"DGS10_{cutoff:%Y%m%d}"
    if reader.fieldnames != ["observation_date", column]:
        raise ValueError(f"Expected columns observation_date, {column}.")
    rows = []
    for row in reader:
        observed = date.fromisoformat(row["observation_date"])
        if observed > cutoff:
            raise ValueError("Observation dated after its vintage.")
        value = row[column].strip()
        if value not in ("", "."):
            rows.append((observed, float(value)))
    if len(rows) < 2 or rows != sorted(set(rows)):
        raise ValueError("Vintage needs two or more ordered, unique observations.")
    return rows


def shared_rate(decision_date: str, vintage: str) -> dict:
    """Latest DGS10 yield knowable on decision_date from the given vintage."""
    decided = date.fromisoformat(decision_date)
    if date.fromisoformat(vintage) > decided:
        raise ValueError(f"Vintage {vintage} was not published by decision date {decision_date}.")
    rows = [r for r in read_vintage(vintage) if r[0] <= decided]
    observed, pct = rows[-1]
    return {
        "decision_date": decision_date,
        "vintage": vintage,
        "observation_date": observed.isoformat(),
        "yield_pct": pct,
        "rate": round(pct / 100, 6),
    }


def observation_on(day: str, vintage: str) -> float:
    """Yield % for one exact date in a vintage (for reconciling saved records)."""
    target = date.fromisoformat(day)
    for observed, pct in read_vintage(vintage):
        if observed == target:
            return pct
    raise ValueError(f"No {day} observation in vintage {vintage}.")
