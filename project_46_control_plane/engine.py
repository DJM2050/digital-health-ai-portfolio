from collections import defaultdict
from statistics import median
from project_45_observability.engine import assess

def service_assessment(events):
    return assess(events)

def make_batch_id(value):
    if not value or len(value)>128:
        raise ValueError("Idempotency-Key must contain 1-128 characters")
    return value
