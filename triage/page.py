"""The full report for QA: one HTML file, it opens in any browser."""
from html import escape

from triage.report import RISKS, by_cause, label_of, slack_summary, sort_key
from triage.validate import CLASSES, test_id

STYLE = """
:root { color-scheme: light dark; --line: #8884; --soft: #8881; }
body { font: 16px/1.5 system-ui, sans-serif; max-width: 860px; margin: 32px auto; padding: 0 16px; }
h1 { font-size: 26px; margin-bottom: 4px; }
h2 { font-size: 20px; margin-top: 36px; padding-left: 10px; border-left: 6px solid gray; }
h2.HIGH { border-color: #d33; } h2.MEDIUM { border-color: #e90; } h2.LOW { border-color: #3a7; }
h3 { font-size: 16px; margin: 20px 0 8px; }
.numbers { display: flex; flex-wrap: wrap; gap: 10px; margin: 6px 0 16px; }
.numbers div { border: 1px solid var(--line); border-radius: 8px; padding: 8px 16px; }
.numbers b { display: block; font-size: 24px; }
details { border: 1px solid var(--line); border-radius: 8px; margin: 6px 0; padding: 8px 12px; }
summary { cursor: pointer; } summary span { opacity: .7; font-size: 14px; }
.tag { font-size: 13px; padding: 2px 8px; border-radius: 10px; border: 1px solid; }
.real_bug { color: #d33; } .flaky { color: #b70; } .environment { color: #27c; }
code { display: block; background: var(--soft); padding: 8px; border-radius: 6px; overflow-wrap: anywhere; }
p { margin: 10px 0 4px; } footer { margin-top: 40px; font-size: 13px; opacity: .7; }
pre { white-space: pre-wrap; }
"""


def write_test(item, is_open):
    """Everything the tester needs, without opening anything else."""
    title = "".join(c if c.isalnum() or c in " -_" else "." for c in item["test_title"])
    command = "npx playwright test tests/" + item["test_file"] + ' -g "' + title + '$"'
    h = item["history"]
    before = ", ".join(name + " " + str(n) for name, n in h["old_verdicts"].items()) or "nothing"
    parts = [
        "<details class='test'" + (" open" if is_open else "") + ">",
        "<summary><b>" + escape(item["test_title"]) + "</b> <i class='tag "
        + item["classification"] + "'>" + escape(label_of(item)) + "</i> <span>"
        + escape(item["area"]) + "</span></summary>",
        "<p>Error</p><code>" + escape(item["error"]).replace("\n", "<br>") + "</code>",
        "<p>Open</p><code>" + escape(item["place"]) + "</code>",
        "<p>Run it again</p><code>" + escape(command) + "</code>",
        "<p>Failed " + str(h["failed_nights"]) + " of the last " + str(h["nights"])
        + " nights. Before it was called: " + escape(before) + "</p>",
        "<p>The agent says: " + escape(item["rationale"]) + "</p>",
    ]
    if item["ticket"] != "":
        parts.append("<p>Ticket: " + escape(item["ticket"]) + "</p>")
    parts.append("</details>")
    return "\n".join(parts)


def write_numbers(title, names, items, field):
    parts = ["<p>" + title + "</p><div class='numbers'>"]
    for name in names:
        amount = len([i for i in items if i[field] == name])
        parts.append("<div><b class='" + name + "'>" + str(amount) + "</b>" + name + "</div>")
    parts.append("</div>")
    return "\n".join(parts)


def full_report(result, link):
    title = "Nightly triage " + result["date"]
    parts = ["<!doctype html><html lang='en'><head><meta charset='utf-8'>",
             "<meta name='viewport' content='width=device-width'>",
             "<title>" + escape(title) + "</title><style>" + STYLE + "</style></head><body>",
             "<h1>" + escape(title) + "</h1>"]
    if result["status"] == "failed":
        parts.append("<pre>" + escape(slack_summary(result, link)) + "</pre>")

    items = sorted(result["classifications"], key=sort_key)
    if result["status"] == "ok":
        parts.append("<div>" + str(result["received"]) + " failures received, "
                     + str(len(items)) + " classified</div>")
        parts.append(write_numbers("What it is", CLASSES, items, "classification"))
        parts.append(write_numbers("How urgent it is", RISKS, items, "risk"))

    for risk in RISKS:
        group = [i for i in items if i["risk"] == risk]
        if len(group) == 0:
            continue
        parts.append("<h2 class='" + risk + "'>" + risk + " (" + str(len(group)) + ")</h2>")
        for cluster, same in by_cause(group):
            parts.append("<h3>" + escape(cluster) + " (" + str(len(same)) + ")</h3>")
            for item in same:
                parts.append(write_test(item, is_open=(item is items[0])))

    parts.append("<footer>Model " + escape(result["model"]) + ", prompt " + result["prompt_version"]
                 + ", attempts " + str(result["attempts"]) + ", tokens " + str(result["tokens"])
                 + ", cost USD " + str(round(result["cost_usd"], 4)) + "</footer></body></html>")
    return "\n".join(parts) + "\n"


def check_report(result, failures, report):
    """If 12 tests failed, the report must have those same 12. Not less, not more."""
    sent = sorted([test_id(f) for f in failures])
    classified = sorted([test_id(i) for i in result["classifications"]])
    if sent != classified:
        return "received " + str(len(sent)) + " but classified " + str(len(classified))
    in_report = report.count("<details class='test'")
    if in_report != len(sent):
        return "received " + str(len(sent)) + " but the report has " + str(in_report)
    return ""


def build(result, failures, link):
    """Returns the summary and the report. If the counts do not match, it is a failure."""
    report = full_report(result, link)
    if result["status"] == "ok":
        problem = check_report(result, failures, report)
        if problem != "":
            result["status"] = "failed"
            result["errors"].append(problem)
            result["classifications"] = []
            report = full_report(result, link)
    return slack_summary(result, link), report
