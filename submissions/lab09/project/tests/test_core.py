import unittest

from project.core import aggregate_events


CONFIG = {
    "version": "test",
    "rates": {
        "assistant": {"input": 0.8, "output": 2.4},
        "batch": {"input": 0.4, "output": 1.2},
        "search": {"input": 0.6, "output": 1.8},
    },
    "thresholds": {"error_rate": 0.04},
}


def event(event_id, service="assistant", input_tokens=10, output_tokens=5, status="ok"):
    return {"event_id": event_id, "event_time": "2026-09-01T00:00:00Z", "service": service,
            "input_tokens": input_tokens, "output_tokens": output_tokens, "status": status}


class CoreTests(unittest.TestCase):
    def test_duplicate_event_id_counts_once(self):
        result = aggregate_events([event("e1"), event("e1", input_tokens=999)], CONFIG)
        self.assertEqual(result["valid_unique"], 1)
        self.assertEqual(result["duplicate_dropped"], 1)
        self.assertEqual(result["rows"][0]["input_tokens"], 10)

    def test_negative_tokens_are_rejected(self):
        result = aggregate_events([event("e1", input_tokens=-1)], CONFIG)
        self.assertEqual(result["valid_unique"], 0)
        self.assertEqual(result["rejected"][0]["reason"], "invalid_input_tokens")

    def test_cost_formula(self):
        result = aggregate_events([event("e1", input_tokens=1_000_000, output_tokens=1_000_000)], CONFIG)
        self.assertAlmostEqual(result["rows"][0]["estimated_cost_cny"], 3.2, places=6)


if __name__ == "__main__":
    unittest.main()
