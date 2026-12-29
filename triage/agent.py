import json
import time

from starter.fake_llm import PRICING_PER_MTOK, LLMError, LLMTimeoutError, RateLimitError
from starter.history_tool import GET_TEST_HISTORY_SPEC, get_test_history
from triage import config
from triage.history import load_previous_runs, look_back
from triage.prompt import PROMPT_VERSION, SYSTEM_PROMPT
from triage.validate import InvalidOutput, test_id, validate


def run_tool(call, date):
    if call["name"] != "get_test_history":
        return {"error": "unknown tool"}
    try:
        # We set the date, not the model. Without it, it would see future nights.
        return get_test_history(call["arguments"]["test_id"], before_date=date,
                                nights=config.HISTORY_NIGHTS)
    except (KeyError, ValueError) as error:
        return {"error": str(error)}


def add_usage(result, response):
    """Count tokens and money, also for the answers we reject."""
    price = PRICING_PER_MTOK[config.MODEL]
    tokens_in = response.usage.get("input_tokens", 0)
    tokens_out = response.usage.get("output_tokens", 0)
    result["calls"] = result["calls"] + 1
    result["tokens"] = result["tokens"] + tokens_in + tokens_out
    result["cost_usd"] = result["cost_usd"] + (tokens_in * price["input"]
                                               + tokens_out * price["output"]) / 1000000


def ask_model(llm, failures, date, result):
    """One conversation. The model can ask for history before it answers."""
    messages = [{"role": "user", "content": json.dumps(failures)}]
    retried = [f for f in failures if f["retry_count"] > 0]
    asked_history = False
    for turn in range(config.MAX_TOOL_ROUNDS + 1):
        response = llm.complete(system=SYSTEM_PROMPT, messages=messages,
                                model=config.MODEL, tools=[GET_TEST_HISTORY_SPEC],
                                temperature=config.TEMPERATURE)
        add_usage(result, response)
        if response.model != config.MODEL:
            raise LLMError("asked for " + config.MODEL + " but got " + response.model)
        if not response.tool_calls:
            if len(retried) > 0 and not asked_history:
                raise InvalidOutput("it judged retried tests without checking their history")
            return response.content or ""

        asked_history = True
        messages.append({"role": "assistant", "tool_calls": response.tool_calls})
        for call in response.tool_calls:
            messages.append({"role": "tool", "tool_call_id": call["id"],
                             "content": json.dumps(run_tool(call, date))})
    raise InvalidOutput("the model asked for tools too many times")


def find_place(failure):
    """The line of the test that failed, so the tester can open it directly."""
    for line in failure.get("stack_trace", "").split("\n"):
        if "(tests/" in line:
            return line.split("(")[1].split(")")[0]
    return failure["test_file"]


def is_test_or_staging_problem(failure):
    error = failure["error_message"]
    for known in ["ERR_CONNECTION_REFUSED", "Timeout", "not attached to the DOM"]:
        if known in error:
            return True
    # It was still loading, and later it passed.
    return "Received: 'pending'" in error and failure["retry_count"] > 0


def choose_risk(item, failure):
    """Depends on what failed and where. Failing many nights is never enough for HIGH."""
    if item["tracking"] == "in_progress":
        return "IN PROGRESS"         # someone has it, do not alert again
    if item["tracking"] == "fixed":
        return "HIGH"                # it was fixed and it failed again
    if is_test_or_staging_problem(failure):
        if item["needs_review"] or item["classification"] == "real_bug":
            return "MEDIUM"          # it keeps happening, somebody should fix it
        return "LOW"
    # From here the app answered wrong, or we do not know the error.
    if item["priority"] <= config.HIGH_RISK_PRIORITY:
        return "HIGH"                # money, trust or a main flow
    return "MEDIUM"


def add_memory(items, failures, date, tracking):
    """Our code decides what needs review, so it does not depend on the model."""
    previous_runs = load_previous_runs(date)
    failure_of = {}
    for f in failures:
        failure_of[test_id(f)] = f
    for item in items:
        failure = failure_of[test_id(item)]
        item["history"] = look_back(test_id(item), previous_runs)
        item["api_error"] = "Received: 500" in failure["error_message"]
        repeated = item["history"]["failed_nights"] >= config.REVIEW_AFTER
        item["needs_review"] = (item["classification"] != "real_bug"
                                and (repeated or item["api_error"]))
        area = item["test_file"].split("/")[0]
        item["area"] = area
        item["priority"] = config.PRIORITY.get(area, config.OTHER_PRIORITY)
        item["error"] = failure["error_message"]
        item["place"] = find_place(failure)
        entry = tracking.get(test_id(item), {})
        item["tracking"] = entry.get("status", "")
        item["ticket"] = entry.get("ticket", "")
        item["risk"] = choose_risk(item, failure)


def triage(run, llm, tracking, sleep=time.sleep):
    """Always ends in "ok" with everything validated, or in "failed"."""
    failures = run["raw_failures"]
    result = {"date": run["date"], "status": "failed", "model": config.MODEL,
              "prompt_version": PROMPT_VERSION, "received": len(failures),
              "attempts": 0, "calls": 0, "tokens": 0, "cost_usd": 0, "errors": [], "classifications": []}
    if run["total_failures"] != len(failures):
        result["errors"].append("Playwright says " + str(run["total_failures"])
                                + " failures but the file has " + str(len(failures)))
        return result
    names = [test_id(f) for f in failures]
    if len(names) != len(set(names)):
        result["errors"].append("the same test appears twice in the file")
        return result
    if len(failures) == 0:
        result["status"] = "ok"
        return result

    for attempt in range(1, config.MAX_ATTEMPTS + 1):
        result["attempts"] = attempt
        try:
            text = ask_model(llm, failures, run["date"], result)
            items = validate(text, failures)
            add_memory(items, failures, run["date"], tracking)
            result["classifications"] = items
            result["status"] = "ok"
            return result
        except RateLimitError as error:
            result["errors"].append(str(error))
            if attempt < config.MAX_ATTEMPTS:
                sleep(min(error.retry_after_s, config.MAX_WAIT_SECONDS))
        except (LLMTimeoutError, InvalidOutput) as error:
            result["errors"].append(str(error))
        except LLMError as error:
            result["errors"].append(str(error))
            return result        # asking again will not fix this one
    return result
