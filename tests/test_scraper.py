"""Unit tests for the pure parsing/scoring logic in scraper.py.

No network access: links are built locally from synthetic JSON payloads.
Run with: python -m unittest discover -s tests -v   (or pytest)
"""

import base64
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scraper import Server, _decode_vmess  # noqa: E402


def make_link(payload, strip_padding=False):
    raw = json.dumps(payload).encode("utf-8")
    b64 = base64.b64encode(raw).decode("ascii")
    if strip_padding:
        b64 = b64.rstrip("=")
    return "vmess://" + b64


VALID = {
    "v": "2",
    "ps": "test-server",
    "add": "example.com",
    "port": "443",
    "id": "00000000-0000-0000-0000-000000000001",
    "aid": "0",
    "net": "ws",
    "tls": "tls",
    "host": "cdn.example.com",
    "path": "/ws",
    "sni": "example.com",
}


class TestDecodeVmess(unittest.TestCase):
    def test_valid_link(self):
        server = _decode_vmess(make_link(VALID), source_repo="owner/repo")
        self.assertIsNotNone(server)
        self.assertEqual(server.add, "example.com")
        self.assertEqual(server.port, 443)
        self.assertEqual(server.id, VALID["id"])
        self.assertEqual(server.net, "ws")
        self.assertEqual(server.tls, "tls")
        self.assertEqual(server.source_repo, "owner/repo")

    def test_missing_padding_is_fixed(self):
        server = _decode_vmess(make_link(VALID, strip_padding=True))
        self.assertIsNotNone(server)
        self.assertEqual(server.add, "example.com")

    def test_numeric_port_accepted(self):
        payload = dict(VALID, port=8443)
        server = _decode_vmess(make_link(payload))
        self.assertIsNotNone(server)
        self.assertEqual(server.port, 8443)

    def test_garbage_returns_none(self):
        self.assertIsNone(_decode_vmess("vmess://!!!not-base64!!!"))
        self.assertIsNone(_decode_vmess("vmess://"))
        self.assertIsNone(_decode_vmess("not-a-link"))

    def test_non_json_payload_returns_none(self):
        link = "vmess://" + base64.b64encode(b"hello world").decode("ascii")
        self.assertIsNone(_decode_vmess(link))

    def test_non_numeric_port_returns_none(self):
        payload = dict(VALID, port="https")
        self.assertIsNone(_decode_vmess(make_link(payload)))

    def test_out_of_range_port_rejected(self):
        for bad_port in ("0", "-1", "65536", "99999"):
            payload = dict(VALID, port=bad_port)
            self.assertIsNone(
                _decode_vmess(make_link(payload)),
                f"port {bad_port} should be rejected",
            )

    def test_boundary_ports_accepted(self):
        for good_port in ("1", "65535"):
            payload = dict(VALID, port=good_port)
            server = _decode_vmess(make_link(payload))
            self.assertIsNotNone(server)
            self.assertEqual(server.port, int(good_port))

    def test_defaults_applied(self):
        payload = {"add": "a.example.com", "port": "80", "id": "x"}
        server = _decode_vmess(make_link(payload))
        self.assertIsNotNone(server)
        self.assertEqual(server.net, "tcp")
        self.assertEqual(server.scy, "auto")
        self.assertEqual(server.aid, "0")


class TestSafetyScore(unittest.TestCase):
    def test_plain_tcp_scores_zero(self):
        server = Server(add="a", port=80, id="x", net="tcp", tls="")
        self.assertEqual(server.safety_score, 0)

    def test_tls_ws_443_scores_max(self):
        server = Server(add="a", port=443, id="x", net="ws", tls="tls")
        self.assertEqual(server.safety_score, 4)

    def test_reality_counts_like_tls(self):
        server = Server(add="a", port=12345, id="x", net="tcp", tls="reality")
        self.assertEqual(server.safety_score, 2)

    def test_grpc_and_8443_add_points(self):
        server = Server(add="a", port=8443, id="x", net="grpc", tls="")
        self.assertEqual(server.safety_score, 2)


class TestDedupKey(unittest.TestCase):
    def test_same_endpoint_same_key(self):
        a = Server(add="a", port=443, id="x", ps="label-1")
        b = Server(add="a", port=443, id="x", ps="label-2", net="ws")
        self.assertEqual(a.key, b.key)

    def test_different_id_different_key(self):
        a = Server(add="a", port=443, id="x")
        b = Server(add="a", port=443, id="y")
        self.assertNotEqual(a.key, b.key)

    def test_dedup_dict_keeps_one(self):
        servers = [
            Server(add="a", port=443, id="x"),
            Server(add="a", port=443, id="x"),
            Server(add="b", port=443, id="x"),
        ]
        found = {s.key: s for s in servers}
        self.assertEqual(len(found), 2)


if __name__ == "__main__":
    unittest.main()
