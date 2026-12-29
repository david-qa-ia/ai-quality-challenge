"""python -m triage run fixtures/history/2026-09-18.json [--seed 42]"""
import argparse
import json
import sys
from pathlib import Path

from starter.fake_llm import FakeLLM
from triage.agent import triage
from triage.page import build
from triage.tracking import load_tracking


def main():
    parser = argparse.ArgumentParser(prog="triage")
    parser.add_argument("command", choices=["run"])
    parser.add_argument("file")
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()

    try:
        with open(args.file, encoding="utf-8") as f:
            run = json.load(f)
        result = triage(run, FakeLLM(seed=args.seed), load_tracking())
    except (OSError, ValueError, KeyError) as error:
        print("TRIAGE FAILED - could not read the files:", repr(error))
        return 1

    Path("out").mkdir(exist_ok=True)
    link = "out/" + result["date"] + ".html"
    summary, report = build(result, run["raw_failures"], link)
    Path("out/" + result["date"] + ".json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    Path(link).write_text(report, encoding="utf-8")
    print(summary)
    return 0 if result["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
