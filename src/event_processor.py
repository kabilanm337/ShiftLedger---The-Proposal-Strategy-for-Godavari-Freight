
from datetime import datetime


def validate_event(event):
    required_fields = [
        "event_id",
        "entity_id",
        "attribute",
        "value",
        "source",
        "event_time"
    ]

    for field in required_fields:
        if field not in event:
            return False

    try:
        datetime.fromisoformat(event["event_time"])
    except (ValueError, TypeError):
        return False

    allowed_sources = {
        "CUSTOMER",
        "CARRIER",
        "WMS",
        "SUPERVISOR"
    }

    if event["source"] not in allowed_sources:
        return False

    return True
