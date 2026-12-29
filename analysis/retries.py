import json
from pathlib import Path

retried = 0
retried_flaky = 0
not_retried = 0
not_retried_flaky = 0

for path in sorted(Path("fixtures/history").glob("*.json")):
    with open(path, encoding="utf-8") as f:
        run = json.load(f)

    retries = {}
    for r in run["raw_failures"]:
        retries[r["test_file"] + "::" + r["test_title"]] = r["retry_count"]

    for c in run["classifications"]:
        test = c["test_file"] + "::" + c["test_title"]
        if retries[test] > 0:
            retried = retried + 1
            if c["classification"] == "flaky":
                retried_flaky = retried_flaky + 1
        else:
            not_retried = not_retried + 1
            if c["classification"] == "flaky":
                not_retried_flaky = not_retried_flaky + 1

print("Retried:", retried, "- marked flaky:", retried_flaky)
print("Not retried:", not_retried, "- marked flaky:", not_retried_flaky)