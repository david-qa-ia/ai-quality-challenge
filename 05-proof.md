# Proof

| | Old agent | New agent |
|---|---|---|
| real_bug recall | 2 of 5 | 4 of 5 |
| Bugs shown as urgent (HIGH risk in the new one) | 2 of 5 | 5 of 5 |
| Not a bug, but called real_bug | 0 of 8 | 1 of 8 |
| Not a bug, but marked as urgent | 0 of 8 | 0 of 8 |
| Coverage | 571 of 595 | 595 of 595 |
| Nights with a complete answer | 23 of 30 | 30 of 30 |

## What it proves, and what it does not
It proves that the system does not lose failures, and that it shows bugs that the old
one hid. The gold set has 13 failures. They were picked (with the AI
assistant) to cover every type of error, with and without retries, plus one the old agent lost.

It does not prove real accuracy: 13 cases are few, only one person labeled them, and the model is fake.
The first eval gave 2 of 5. I found that the model sometimes skipped the history, so I made
that step mandatory, and I wrote the risk rules after seeing it. I used the same 13 cases to check it, so
the result is optimistic. The model changes its answers, so the eval runs 5 seeds and all of them
must pass. The table is seed 42.

## What would make me revert
- A failure is missing from the report and nobody is told. One time is enough.
- A bug in payments reaches production and the agent had not shown it.
- The team stops reading the report, because that was the original problem.

## What got worse
**More work for the team.** My first version asked for attention on 504 of 595 failures (85%).
The old agent called 65 a bug. So I split them by risk: 108 HIGH (about 4 a night), 399 MEDIUM
and 88 LOW. The HIGH list is short, but the MEDIUM list is long.
**The risk of that split:** a real bug can look like a screen problem. If the "Pay now" button
never appears, it is MEDIUM and can wait. I accept that to avoid false alarms in HIGH.
A test marked IN PROGRESS stops alerting, so a new and different error in it could be missed.
It costs about 2 cents of a dollar per night with the fake prices. It makes more calls to the model, and a bad night can end with no triage at all.
