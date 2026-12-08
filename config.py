"""The one place the system gets its decision date and 10-year rate."""

import json
from pathlib import Path

from shared_rate import observation_on

CONFIG_PATH = Path(__file__).resolve().parent / "config.json"


def load_rate() -> dict:
    """Decision date, vintage, and the DGS10 yield observed on the decision date."""
    config = json.loads(CONFIG_PATH.read_text())
    if config["series"] != "DGS10":
        raise ValueError("Only the DGS10 series is supported.")
    pct = observation_on(config["decision_date"], config["vintage"])
    return {
        "decision_date": config["decision_date"],
        "vintage": config["vintage"],
        "observation_date": config["decision_date"],
        "yield_pct": pct,
        "rate": round(pct / 100, 6),
        "vintage_after_decision_date": config["vintage"] > config["decision_date"],
    }
