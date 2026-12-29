# Evidence

## How I searched
I started from my predictions and checked them with small scripts in
`analysis/`, over all 30 runs (595 failures received, 571 classified).
An AI assistant wrote the scripts and computed the totals. I reviewed them.

## Defect 1 - Every retried test is called flaky (the most important)
- **Proof:** 252 of 252 classified failures with `retry_count > 0` are flaky.
  0 of 319 without retries are flaky. (`analysis/retries.py`)
- **Example:** 2026-09-18, "should capture card payment", 1 retry, flaky, 0.91.
  This is the test linked to IT-3471, card captured twice on retry.
- **Predicted:** yes (prediction 1). I missed one part: escaped bugs were also
  often marked environment.
- **Cost:** a pass on retry does not mean "no bug". It means the result is not
  always the same, and we do not know yet if the test or the product changes.
  Here it hid lost money and lost trust.

## Defect 2 - Failures disappear and Slack does not say it
- **Proof:** 24 failures are missing in 7 runs. On 2026-08-11 it received 11
  and Slack said "7 failures explained". (`analysis/missing.py`)
- **Also:** on 2026-09-18 the file has 27 failures, 9 of them flaky, but Slack
  said 26 and 8 flaky.
- **Predicted:** no.
- **Cost:** the team thinks it saw everything. Two of the lost failures were the
  VIP login test, linked to IT-3390 (2026-08-28 and 2026-09-01), just before
  that bug was reported on 2026-09-02.

## Defect 3 - Confidence and rationale give no information
- **Proof:** confidence is always between 0.83 and 0.92, with almost the same
  average for the three classes (0.87). 571 rationales use only 3 sentences.
- **Predicted:** partly (prediction 2, generic rationales). I noticed the
  confidence problem after writing my predictions.
- **Cost:** 0.91 looks safe, so people trust wrong answers.

## Which one matters most
Defect 1. Anything that loses money or trust in the brand is the worst case,
and this rule hides exactly that kind of bug.