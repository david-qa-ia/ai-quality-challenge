# Nightly triage agent

Python 3.11+, no API key. Run everything from this folder.

```
pip install -r requirements.txt
python -m triage run fixtures/history/2026-09-18.json --seed 42   # summary, and full report in out/
python evals/run_eval.py                                          # old agent vs new agent
python analysis/retries.py                                        # evidence (also missing, repetition, escaped_bugs)
```
