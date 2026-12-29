import json
from pathlib import Path

total_missing = 0

for path in sorted(Path("fixtures/history").glob("*.json")):
    with open(path, encoding="utf-8") as f:
        run = json.load(f)

    answered = []
    for c in run["classifications"]:
        answered.append(c["test_file"] + "::" + c["test_title"])

    missing = []
    for r in run["raw_failures"]:
        test = r["test_file"] + "::" + r["test_title"]
        if test not in answered:
            missing.append(test)

    if len(missing) > 0:
        print()
        print(run["date"], "received", len(run["raw_failures"]), "- missing", len(missing))
        print("  Slack said:", run["slack_summary"])
        for test in missing:
            print("   -", test)
        total_missing = total_missing + len(missing)

print()
print("Total missing:", total_missing)