"""Check the model's answer. Nothing is used before it passes here."""
import json

CLASSES = ["real_bug", "flaky", "environment"]


class InvalidOutput(Exception):
    """The answer is wrong and we must ask again."""


def test_id(item):
    return item["test_file"] + "::" + item["test_title"]


def read_json(text):
    # Repair: remove text or ``` around the JSON.
    start = text.find("{")
    end = text.rfind("}")
    try:
        return json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        raise InvalidOutput("the answer is not valid JSON")


def validate(text, failures):
    data = read_json(text)
    if not isinstance(data, dict) or not isinstance(data.get("classifications"), list):
        raise InvalidOutput("there is no list of classifications")

    sent = [test_id(f) for f in failures]
    items = []
    answered = []

    for c in data["classifications"]:
        if not isinstance(c, dict):
            raise InvalidOutput("an item is not an object")
        for field in ["test_file", "test_title", "cluster", "classification", "rationale"]:
            if not isinstance(c.get(field), str) or c[field] == "":
                raise InvalidOutput("an item has no " + field)

        # Repair: "Real Bug" -> "real_bug"
        name = c["classification"].strip().lower().replace(" ", "_")
        if name not in CLASSES:
            raise InvalidOutput("unknown classification: " + name)

        if test_id(c) not in sent:
            raise InvalidOutput("invented test: " + test_id(c))
        if test_id(c) in answered:
            raise InvalidOutput("repeated test: " + test_id(c))

        answered.append(test_id(c))
        items.append({
            "test_file": c["test_file"],
            "test_title": c["test_title"],
            "cluster": c["cluster"],
            "classification": name,
            "rationale": c["rationale"],
        })

    missing = len(sent) - len(answered)
    if missing > 0:
        raise InvalidOutput(str(missing) + " failures are missing")
    return items
