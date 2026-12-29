"""The memory of the agent: what happened with a test on previous nights."""
import json
from pathlib import Path

from starter.history_tool import DEFAULT_HISTORY_DIR
from triage import config
from triage.validate import test_id


def load_previous_runs(date):
    runs = []
    for path in sorted(Path(DEFAULT_HISTORY_DIR).glob("*.json")):
        if path.stem < date:     # only the past, never the future
            with open(path, encoding="utf-8") as f:
                runs.append(json.load(f))
    return runs[-config.HISTORY_NIGHTS:]


def look_back(test, previous_runs):
    failed = 0
    verdicts = {}
    for run in previous_runs:
        for r in run["raw_failures"]:
            if test_id(r) == test:
                failed = failed + 1
        for c in run["classifications"]:
            if test_id(c) == test:
                name = c["classification"]
                verdicts[name] = verdicts.get(name, 0) + 1
    return {"failed_nights": failed, "nights": len(previous_runs), "old_verdicts": verdicts}
