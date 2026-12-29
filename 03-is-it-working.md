# Is it working?

**No.** It gives an answer every night, but it hides the tests that need attention.

## One number, without labels: repeated failures that were dismissed
A test that keeps failing should not be called "not a bug" every time. So I took the
tests that had already failed on 3 or more of the last 5 nights, and counted how many
the agent called flaky or environment. (`analysis/repetition.py`)

**386 of 434 = 89%.** It was 89% in the first 15 runs and 89% in the last 15.

So the agent did not get worse, but it did not get better either. My prediction 3 was
half right: quality did not drop, but there is no feedback loop, so after 30 runs it
makes the same mistake as on day one. A useful agent should learn from every run. What changed is the volume: from 6-11 failures a night to 24-35 since
2026-08-31, so now the problem is easier to see.

**Limit:** this does not prove that they are all bugs. Staging can be broken for weeks.
It proves that nobody was asked to look.

## What the six escaped bugs tell us
**We can say:**
- In 5 of 6, the linked test was failing before the bug was reported. The warning was there.
- In 1 of 6 (IT-3466) the linked test never failed. The agent could not see that bug.
  That is a gap in the test, not in the agent.

**We cannot say:**
- The accuracy of the agent. Six cases are too few, and they are only the bugs that
  escaped. We do not see the bugs it caught, or the ones nobody has found yet.
- That every failure of a linked test was that bug. The error changes from night to night.
