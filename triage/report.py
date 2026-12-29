"""The short Slack message. The full report is in page.py."""
from triage import config

# IN PROGRESS goes last: somebody is already working on it.
RISKS = ["HIGH", "MEDIUM", "LOW", "IN PROGRESS"]
ORDER = {"real_bug": 0, "flaky": 1, "environment": 1}


def sort_key(item):
    return (RISKS.index(item["risk"]), item["priority"], ORDER[item["classification"]], -item["history"]["failed_nights"])


def clean(text):
    return " ".join(text.split())     # everything in one line


def label_of(item):
    label = item["classification"]
    if item["api_error"]:
        label = label + ", API error 500"
    if item["tracking"] == "fixed":
        label = label + ", CAME BACK AFTER THE FIX " + item["ticket"]
    return label


def describe(item):
    return item["test_title"] + " (" + item["test_file"] + ") - " + label_of(item)


def count_by(items, field):
    """How many items for each value, the biggest group first."""
    count = {}
    for item in items:
        count[item[field]] = count.get(item[field], 0) + 1
    return sorted(count.items(), key=lambda pair: -pair[1])


def by_cause(items):
    """Same cause together. The cause with the most important test goes first."""
    clusters = []
    for item in items:
        if item["cluster"] not in clusters:
            clusters.append(item["cluster"])
    return [(name, [i for i in items if i["cluster"] == name]) for name in clusters]


def slack_summary(result, link):
    title = "Nightly triage " + result["date"]
    if result["status"] == "failed":
        return "\n".join([
            "TRIAGE FAILED - " + title,
            str(result["received"]) + " failures received, 0 classified. Please read the raw report.",
            "Last error: " + result["errors"][-1],
        ])

    items = sorted(result["classifications"], key=sort_key)
    if len(items) == 0:
        return title + ": no failures."
    lines = [title + ": " + str(result["received"]) + " failures received, "
             + str(len(items)) + " classified",
             "Result: " + " | ".join(name + " " + str(n) for name, n in count_by(items, "classification"))]
    for risk in RISKS:
        group = [i for i in items if i["risk"] == risk]
        if len(group) > 0:
            lines.append(risk + " - " + str(len(group)))
            for cluster, same in by_cause(group):
                areas = [name for name, n in count_by(same, "area")]
                lines.append("  - " + clean(cluster) + ": " + str(len(same)) + " (" + ", ".join(areas) + ")")

    urgent = [i for i in items if i["risk"] == "HIGH"]
    if len(urgent) > 0:
        lines.append("Start here (money, trust, main flows):")
        for number, item in enumerate(urgent[:config.TOP_ITEMS], start=1):
            lines.append(str(number) + ". " + describe(item))
    lines.append("All " + str(len(items)) + " failures: " + link)
    return "\n".join(lines)
