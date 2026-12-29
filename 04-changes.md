# Changes

| Change | Where | Defect it fixes |
|---|---|---|
| Removed "if it passed on retry, it is flaky". Now: a pass on retry does not prove there is no bug | prompt 2.0 | 1 - 252 of 252 retried tests called flaky |
| The model must check the history of retried tests, or its answer is rejected | prompt + `agent.py` | 1 |
| Our code checks the last 10 nights. A flaky or environment failure that repeats (3+) is MEDIUM, so it is not forgotten | `agent.py` | 1 - IT-3471 was dismissed for weeks |
| Each failure has a risk: HIGH (the app answered wrong in payments, booking, login or dispatch), MEDIUM (it repeats, but it looks like the test or staging), LOW (the rest). Failing many nights is never enough for HIGH, to avoid false alarms. QA checks first and then passes it on | `agent.py` | 1 - before, flaky and environment meant "nobody looks" |
| `tracking.json`: a test marked in progress is counted but does not alert again. If it was fixed and fails again, it is HIGH risk | `tracking.py` | 1 - without this, the same alerts every day are ignored again |
| The report groups tests by cause and gives the tester the error, the line to open and the command to run again. It is an HTML page | `page.py` | 3 - generic rationales did not help anybody to investigate |
| Slack sums up each cause by risk, and shows first what touches money, trust and the main flows | `config.py`, `report.py` | 1 - the worst bugs looked like any other |
| Every answer must have exactly the tests we sent: none missing, invented or repeated | `validate.py` | 2 - 24 failures lost in 7 runs |
| The final report is compared again with the input. If the tests are not the same, it fails | `page.py` | 2 - Slack said 26, the file had 27 |
| Slack says how many were received and how many were classified | `report.py` | 2 - "7 failures explained" hid 4 |
| Cluster sizes from the model are not used. We count them again from the validated tests | `validate.py`, `report.py` | 2 - on 2026-09-18 the clusters added up to 26, not 27 |
| Confidence removed. The full report shows facts: how many nights it failed and what it was called before | prompt, `page.py` | 3 - always 0.83 to 0.92 |

Not from section 2, but required: the model is fixed in `config.py`, and the run stops
if another model answers.

## Bad outputs: repair, retry or fail
| Problem | What we do | Why |
|---|---|---|
| Text or ``` around the JSON | Repair | The content is complete |
| "Real Bug" instead of `real_bug` | Repair | The meaning is clear |
| Cut JSON, missing, invented or repeated tests, empty fields | Retry | We would have to guess |
| Retried tests judged without history | Retry | It skipped a required step |
| Rate limit or timeout | Retry (rate limit: wait up to 5 s) | It is temporary |
| Bad request, or a different model answered | Fail now | Asking again does not fix it |
| 5 attempts without a valid answer | TRIAGE FAILED | Better no triage than a partial one |
