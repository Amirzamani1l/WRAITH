"""Unit tests for Prober ranking (pure: ping results are injected, no network).

Run with: python -m unittest discover -s tests -v   (or pytest)
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from prober import Prober  # noqa: E402
from scraper import Server  # noqa: E402


def make_prober(entries):
    """entries: list of (server, ping_ms or None)."""
    prober = Prober([server for server, _ in entries])
    for server, ping in entries:
        prober.results[server.key].ping_ms = ping
    return prober


class TestRanking(unittest.TestCase):
    def test_fastest_first(self):
        slow = Server(add="slow", port=443, id="1")
        fast = Server(add="fast", port=443, id="2")
        prober = make_prober([(slow, 200.0), (fast, 50.0)])
        self.assertEqual([s.add for s in prober.ranked_servers()], ["fast", "slow"])
        self.assertEqual(prober.best_server().add, "fast")

    def test_dead_servers_excluded(self):
        dead = Server(add="dead", port=443, id="1")
        alive = Server(add="alive", port=443, id="2")
        prober = make_prober([(dead, None), (alive, 300.0)])
        self.assertEqual([s.add for s in prober.ranked_servers()], ["alive"])

    def test_safety_score_offsets_ping(self):
        # safety_score 4 = 120ms discount, so 150ms safe beats 100ms plain
        plain = Server(add="plain", port=80, id="1", net="tcp", tls="")
        safe = Server(add="safe", port=443, id="2", net="ws", tls="tls")
        prober = make_prober([(plain, 100.0), (safe, 150.0)])
        self.assertEqual(prober.best_server().add, "safe")

    def test_exclude_keys(self):
        a = Server(add="a", port=443, id="1")
        b = Server(add="b", port=443, id="2")
        prober = make_prober([(a, 10.0), (b, 20.0)])
        ranked = prober.ranked_servers(exclude_keys={a.key})
        self.assertEqual([s.add for s in ranked], ["b"])

    def test_no_candidates(self):
        a = Server(add="a", port=443, id="1")
        prober = make_prober([(a, None)])
        self.assertEqual(prober.ranked_servers(), [])
        self.assertIsNone(prober.best_server())

    def test_get_ping(self):
        a = Server(add="a", port=443, id="1")
        prober = make_prober([(a, 42.0)])
        self.assertEqual(prober.get_ping(a), 42.0)
        unknown = Server(add="zzz", port=443, id="9")
        self.assertIsNone(prober.get_ping(unknown))


if __name__ == "__main__":
    unittest.main()
