"""Of the tests that already failed 3+ of the last 5 nights, how many were NOT called a bug?"""
import json
from pathlib import Path

NIGHTS = 5
MIN_FAILED = 3


def name(item):
    return item["test_file"] + "::" + item["test_title"]


runs = []
for path in sorted(Path("fixtures/history").glob("*.json")):
    with open(path, encoding="utf-8") as f:
        runs.append(json.load(f))


def measure(first, last):
    repeated = 0
    dismissed = 0
    for i in range(max(first, NIGHTS), last):
        for c in runs[i]["classifications"]:
            failed = 0
            for old in runs[i - NIGHTS:i]:
                if name(c) in [name(r) for r in old["raw_failures"]]:
                    failed = failed + 1
            if failed >= MIN_FAILED:
                repeated = repeated + 1
                if c["classification"] != "real_bug":
                    dismissed = dismissed + 1
    print(runs[first]["date"], "to", runs[last - 1]["date"], ":", dismissed, "of", repeated,
          "=", round(100 * dismissed / repeated), "%")


measure(0, len(runs))
measure(0, 15)
measure(15, len(runs))
