"""All the decisions in one place."""

MODEL = "drvn-sim-1.0"   # fixed on purpose: the default alias changes alone
TEMPERATURE = 0          # we want the same answer for the same input
MAX_ATTEMPTS = 5         # tries before we give up and say it
MAX_TOOL_ROUNDS = 2      # how many times the model can ask for history
MAX_WAIT_SECONDS = 5     # longest wait after a rate limit

HISTORY_NIGHTS = 10      # how far back we look
REVIEW_AFTER = 3         # a test or staging problem on this many nights is MEDIUM, not LOW
TOP_ITEMS = 5            # tests shown in Slack, the rest go in the report

# What we look at first: money, trust, and the main flows. 1 is the most urgent.
PRIORITY = {
    "payment": 1,     # money
    "booking": 2,     # prices and the main flow
    "portal": 3,      # login: customers cannot enter
    "dispatch": 3,    # no chauffeur, no trip
    "chauffeur": 4,
    "boarding": 4,
}
OTHER_PRIORITY = 5
HIGH_RISK_PRIORITY = 3   # only areas 1 to 3 can be HIGH risk
