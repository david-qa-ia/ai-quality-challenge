"""What people are already doing about each test. The team edits tracking.json by hand.

Example of tracking.json:
[
  {"test": "payment/checkout.spec.ts::should capture card payment",
   "status": "in_progress", "ticket": "ABC-123"}
]
status is "in_progress" (someone is working on it) or "fixed" (it should not fail again).
"""
import json

STATUSES = ["in_progress", "fixed"]


def load_tracking(path="tracking.json"):
    with open(path, encoding="utf-8") as f:
        entries = json.load(f)
    tracking = {}
    for entry in entries:
        if entry["status"] not in STATUSES:
            raise ValueError("unknown status in " + path + ": " + str(entry["status"]))
        tracking[entry["test"]] = entry
    return tracking
