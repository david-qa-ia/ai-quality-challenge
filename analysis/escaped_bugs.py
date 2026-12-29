import json
from pathlib import Path

with open("jira/escaped_bugs.json", encoding="utf-8") as f:
    bugs = json.load(f)

for bug in bugs:
    print()
    print(bug["jira"], "-", bug["title"], "- reported", bug["reported"])
    for path in sorted(Path("fixtures/history").glob("*.json")):
        with open(path, encoding="utf-8") as f:
            run = json.load(f)
        for c in run["classifications"]:
            test = c["test_file"] + "::" + c["test_title"]
            if test == bug["linked_test"]:
                print("  ", run["date"], c["classification"], c["confidence"])