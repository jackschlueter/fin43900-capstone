"""The one place the system gets its decision date and 10-year rate."""

import json
from pathlib import Path

from shared_rate import observation_on

CONFIG_PATH = Path(__file__).resolve().parent / "config.json"

# The only allowed runs whose rate is observed on a date other than the decision date.
EXPERIMENTS = {
    "rate_2026-11-02": {"rate_observation_date": "2026-11-02", "vintage": "2026-11-03"},
}


def check_rate_dates(info: dict) -> None:
    """Allow an off-decision-date rate only for a named, matching experiment."""
    if info["rate_observation_date"] == info["decision_date"]:
        if info.get("experiment") is not None:
            raise ValueError(f"Experiment {info['experiment']!r} must observe the rate on another date.")
        return
    spec = EXPERIMENTS.get(info.get("experiment"))
    if spec is None:
        raise ValueError(f"Rate observed {info['rate_observation_date']}, not on decision date "
                         f"{info['decision_date']}, but the run is not marked as a named experiment.")
    for field, expected in spec.items():
        if info[field] != expected:
            raise ValueError(f"Experiment {info['experiment']!r} needs {field}={expected!r}, got {info[field]!r}.")


def load_rate(config: dict | None = None) -> dict:
    """Decision date, rate observation date, vintage, and the DGS10 yield on that date."""
    config = config or json.loads(CONFIG_PATH.read_text())
    if config["series"] != "DGS10":
        raise ValueError("Only the DGS10 series is supported.")
    info = {
        "decision_date": config["decision_date"],
        "rate_observation_date": config.get("rate_observation_date", config["decision_date"]),
        "vintage": config["vintage"],
        "experiment": config.get("experiment"),
    }
    check_rate_dates(info)
    pct = observation_on(info["rate_observation_date"], info["vintage"])
    return dict(info, yield_pct=pct, rate=round(pct / 100, 6),
                vintage_after_decision_date=info["vintage"] > info["decision_date"])
