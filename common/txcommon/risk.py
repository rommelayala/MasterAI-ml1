"""Traffic light shared by the model API, the pipeline and the dashboard."""
GREEN, YELLOW, RED = "green", "yellow", "red"
LOW, HIGH = 0.30, 0.70  # decision log 2026-12-03: initial limits, tuned with Recall and Precision


def to_light(score):
    return RED if score >= HIGH else YELLOW if score >= LOW else GREEN
