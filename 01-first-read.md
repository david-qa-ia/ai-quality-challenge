# First read

Written after reading only `prompts/classify.md`.

## 1. Real bugs will be hidden as "flaky"
The prompt says flaky is "not a real problem". For me, a flaky test is
something to investigate, because it can be a real bug.
- **Confirm:** bugs that reached production were marked flaky before.
- **Rule out:** those bugs were marked real_bug.

## 2. It will judge the error text, not the business impact
The agent has no business rules and no test cases, so it does not know
what each test protects.
- **Confirm:** rationales only repeat the error, or are generic.
- **Rule out:** rationales explain what the test should check.

## 3. Quality will get worse and nobody will notice (not the model)
There is no feedback loop. Nobody compares the answers with reality.
- **Confirm:** the output changes over the weeks and nothing warns the team.
- **Rule out:** the output is stable, or there is a check on its quality.

## AI use
I used an AI assistant to structure and translate this file. The ideas are mine.
The assistant had seen one sample run and the bug list before.