"""Project 09: fixed-rate simulated cost and per-service error diagnosis."""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

ALLOWED_SERVICES = ("assistant", "batch", "search")
ALLOWED_STATUS = ("ok", "error")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_config(path):
    config = read_json(path)
    for service in ALLOWED_SERVICES:
        if service not in config["rates"]:
            raise ValueError(f"rates missing service: {service}")
    return config


def _invalid_reason(row):
    event_id = row.get("event_id")
    if not isinstance(event_id, str) or not event_id.strip():
        return "missing_event_id"
    if row.get("service") not in ALLOWED_SERVICES:
        return "unknown_service"
    for field in ("input_tokens", "output_tokens"):
        value = row.get(field)
        if type(value) is not int or value < 0:
            return f"invalid_{field}"
    if row.get("status") not in ALLOWED_STATUS:
        return "unknown_status"
    try:
        datetime.fromisoformat(str(row.get("event_time", "")).replace("Z", "+00:00"))
    except ValueError:
        return "invalid_event_time"
    return None


def _cost(input_tokens, output_tokens, rate):
    return (input_tokens / 1_000_000) * rate["input"] + (output_tokens / 1_000_000) * rate["output"]


def aggregate_events(events, config):
    """Deduplicate by event_id, apply quality rules, then aggregate per service."""
    threshold = float(config["thresholds"]["error_rate"])
    rates = config["rates"]
    buckets = {service: {"requests": 0, "input_tokens": 0, "output_tokens": 0, "errors": 0}
               for service in ALLOWED_SERVICES}
    seen = set()
    rejected = []
    duplicates = 0
    for row in events:
        reason = _invalid_reason(row)
        if reason:
            rejected.append({"event_id": row.get("event_id"), "reason": reason})
            continue
        event_id = row["event_id"]
        if event_id in seen:
            duplicates += 1
            continue
        seen.add(event_id)
        bucket = buckets[row["service"]]
        bucket["requests"] += 1
        bucket["input_tokens"] += int(row["input_tokens"])
        bucket["output_tokens"] += int(row["output_tokens"])
        bucket["errors"] += int(row["status"] == "error")

    rows = []
    for service in ALLOWED_SERVICES:
        bucket = buckets[service]
        requests = bucket["requests"]
        error_rate = round(bucket["errors"] / requests, 6) if requests else 0.0
        cost = round(_cost(bucket["input_tokens"], bucket["output_tokens"], rates[service]), 6)
        rows.append({
            "service": service,
            "requests": requests,
            "input_tokens": bucket["input_tokens"],
            "output_tokens": bucket["output_tokens"],
            "errors": bucket["errors"],
            "error_rate": error_rate,
            "estimated_cost_cny": cost,
            "cost_per_request_cny": round(cost / requests, 6) if requests else 0.0,
            "flagged": requests > 0 and error_rate > threshold,
        })
    return {
        "valid_unique": len(seen),
        "duplicate_dropped": duplicates,
        "rejected": rejected,
        "rows": rows,
        "flagged_services": [row["service"] for row in rows if row["flagged"]],
        "thresholds": {"error_rate": threshold},
        "rates_version": config["version"],
    }
