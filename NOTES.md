# Notes

## Left out, and why
- **Learning from corrections.** The agent has memory, but it does not learn. If it learned from
  its own answers, it would repeat its mistakes. Next step: a person corrects it, the correction
  goes to `gold.jsonl`, and the eval says if it improved.
- **More labels.** 13 is a start. I would grow it to 20-50 real cases, with two people labeling
  separately. If they do not agree, the rule is not clear.
- **Playwright healer.** Playwright has an agent that repairs tests. It could propose a fix for the
  MEDIUM screen problems. Never for HIGH: it could hide a real bug. A person approves each change.
- **Private data.** With a real model, remove internal URLs and customer data before sending errors.
- **Business rules and test cases (BDD).** The agent still does not know what each test protects.
  I only used the folder name to set the priority. I would give it the goal of each test, for example:
  "Given a valid card, when the customer pays, then the card is charged only once". Then it can
  compare the failure with that goal. This is what I would ask the team for first.
- **A list of known failures.** What usually fails on this site, what it means and what to do. For
  example: "connection refused = staging is down, check the service before the test". The agent
  would look there first. A person adds each entry after the real cause is confirmed.
- **Severity and steps to reproduce.** It only receives the error, so it would invent them.
- **Tracking connected to Jira.** The 504 alerts come from only 35 different tests, so I added
  `tracking.json` to say who is on it. It is edited by hand and starts empty. Design for later:
  1. Slack shows a "Create bug" button on each HIGH risk test. A person decides, not the agent.
  2. Before creating, search Jira for an open bug of the same test, so we do not repeat it.
  3. Create the bug with data we already have: test, error, date, link to the report.
  4. The Jira status replaces `tracking.json`: open = in progress, done = fixed.
  This is normal code, with no second agent and no extra tokens. A model does not help here.
  I left it out because the challenge says not to post anything, and it needs accounts.
- **A real link in Slack.** Today it is a local file path.
- **Unit tests.** Wrong counts and broken inputs were checked once with a throwaway script. They should be automatic.

## A question for the team
329 of 595 failures have `retry_count: 0`. Were retries turned off, or is the data missing? It changes
how much we can trust the word "flaky".

## Not in this repo, but important
IT-3466 escaped because its test never failed. That test needs to be fixed, not the agent.

## Time and AI use
- Time: about 1 hour and a half.
- An AI assistant wrote most of the code and the English. The predictions, the labels, the
  priorities, the REVIEW idea, the risk levels, the "in progress" status, the count check and the "no partial triage" decision are mine.
  It also questioned some of my labels, and I changed four of them.
