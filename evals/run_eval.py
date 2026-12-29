"""Compare the original agent and the new one with my labels. Offline, fixed seeds.

python evals/run_eval.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from starter.fake_llm import FakeLLM
from triage.agent import triage
from triage.page import build
from triage.validate import test_id

# The model does not always answer the same, so one good run proves little.
# Every seed must pass, not only the average.
SEEDS = [42, 1, 2, 3, 4]

# If a number is under its limit, the pull request fails.
MIN_RECALL = 0.80
MIN_SHOWN = 1.00       # it is marked HIGH risk
MIN_COVERAGE = 0.95
MIN_VALID = 0.95


def load_gold():
    gold = []
    with open("evals/gold.jsonl", encoding="utf-8") as f:
        for line in f:
            gold.append(json.loads(line))
    return gold


def score(name, gold, answers, runs, valid, details):
    """answers: {date: [classified items]}. valid: how many nights had a complete answer."""
    bugs = 0
    bugs_found = 0
    bugs_shown = 0
    not_bugs = 0
    false_alarms = 0
    for g in gold:
        answer = "missing"
        risk = ""
        for item in answers[g["date"]]:
            if test_id(item) == test_id(g):
                answer = item["classification"]
                risk = item.get("risk", "")
        if g["label"] == "real_bug":
            bugs = bugs + 1
            if answer == "real_bug":
                bugs_found = bugs_found + 1
            if risk == "HIGH" or (risk == "" and answer == "real_bug"):
                bugs_shown = bugs_shown + 1
        else:
            not_bugs = not_bugs + 1
            if answer == "real_bug":
                false_alarms = false_alarms + 1
        if details:
            print("  ", name, g["date"], g["test_title"], "| mine:", g["label"], "| agent:", answer, risk)

    received = sum(len(run["raw_failures"]) for run in runs)
    classified = sum(len(items) for items in answers.values())
    result = {"recall": bugs_found / bugs, "shown": bugs_shown / bugs, "coverage": classified / received,
              "valid": valid / len(runs)}
    print(name, "- real_bug recall:", bugs_found, "of", bugs,
          "| bugs marked HIGH risk:", bugs_shown, "of", bugs,
          "| false alarms:", false_alarms, "of", not_bugs,
          "| coverage:", classified, "of", received,
          "| complete nights:", valid, "of", len(runs))
    return result


def run_new_agent(runs, seed):
    llm = FakeLLM(seed=seed, time_scale=0)
    answers = {}
    valid = 0
    urgent = 0
    cost = 0
    for run in runs:
        result = triage(run, llm, tracking={}, sleep=lambda seconds: None)
        build(result, run["raw_failures"], "report")     # also checks the counts
        answers[run["date"]] = result["classifications"]
        cost = cost + result["cost_usd"]
        if result["status"] == "ok":
            valid = valid + 1
        for item in result["classifications"]:
            if item["risk"] == "HIGH":
                urgent = urgent + 1
    return answers, valid, urgent, cost


def main():
    gold = load_gold()
    runs = []
    for path in sorted(Path("fixtures/history").glob("*.json")):
        with open(path, encoding="utf-8") as f:
            runs.append(json.load(f))

    old_answers = {}
    old_valid = 0
    for run in runs:
        old_answers[run["date"]] = run["classifications"]
        if len(run["classifications"]) == len(run["raw_failures"]):
            old_valid = old_valid + 1

    score("OLD", gold, old_answers, runs, old_valid, details=True)

    problems = []
    for seed in SEEDS:
        answers, valid, urgent, cost = run_new_agent(runs, seed)
        name = "NEW seed " + str(seed)
        new = score(name, gold, answers, runs, valid, details=(seed == SEEDS[0]))
        print("   HIGH risk per night:", round(urgent / len(runs), 1),
              "| cost per night: USD", round(cost / len(runs), 3))
        if new["recall"] < MIN_RECALL:
            problems.append(name + ": real_bug recall is under " + str(MIN_RECALL))
        if new["shown"] < MIN_SHOWN:
            problems.append(name + ": a known bug was not marked HIGH")
        if new["coverage"] < MIN_COVERAGE:
            problems.append(name + ": coverage is under " + str(MIN_COVERAGE))
        if new["valid"] < MIN_VALID:
            problems.append(name + ": valid output is under " + str(MIN_VALID))

    if len(problems) > 0:
        print("EVAL FAILED")
        for problem in problems:
            print("  -", problem)
        return 1
    print("EVAL PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
