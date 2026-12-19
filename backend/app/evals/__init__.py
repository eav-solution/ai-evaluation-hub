"""Metric adapters, written against the ragas and deepeval versions pinned in
requirements.txt. Scores change meaning between versions (DeepEval 4.2 turned
Hallucination, Toxicity and Bias into higher-is-better), so the hub refuses to
start on any other version instead of scoring silently wrong."""

import re
from importlib.metadata import version
from pathlib import Path

REQUIREMENTS = Path(__file__).parents[2] / "requirements.txt"


def check_metric_library_versions() -> None:
    pins = dict(
        re.findall(r"^(ragas|deepeval)==(\S+)", REQUIREMENTS.read_text(), re.M)
    )
    wrong = [
        f"{name} {version(name)} is installed but the metric adapters need {pin}"
        for name, pin in sorted(pins.items())
        if version(name) != pin
    ]
    if len(pins) != 2 or wrong:
        raise RuntimeError(
            "; ".join(wrong or [f"ragas and deepeval must be pinned in {REQUIREMENTS}"])
            + ". Run: pip install -r requirements.txt"
        )


check_metric_library_versions()
