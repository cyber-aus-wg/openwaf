"""Sanitiser for Windows test-host evidence before it leaves the test host.

Run with: python3 -m unittest discover -s tests/protection/windows
"""
import unittest

from sanitise import sanitise_text


class SanitiseText(unittest.TestCase):
    def test_replaces_address_user_and_host_name(self):
        raw = "host SYNTH-HOST-A at 192.0.2.10 as synthetic-admin\\svc"
        out = sanitise_text(raw, {"192.0.2.10": "<windows-test-host>",
                                  "SYNTH-HOST-A": "<windows-test-host>",
                                  "synthetic-admin": "<test-admin>"})
        self.assertNotIn("192.0.2.10", out)
        self.assertNotIn("SYNTH-HOST-A", out)
        self.assertNotIn("synthetic-admin", out)
        self.assertIn("<windows-test-host>", out)

    def test_longer_names_replaced_before_their_prefixes(self):
        raw = "SYNTH-HOST-A-02 and SYNTH-HOST-A"
        out = sanitise_text(raw, {"SYNTH-HOST-A": "<host>", "SYNTH-HOST-A-02": "<host-2>"})
        self.assertEqual(out, "<host-2> and <host>")

    def test_unrelated_text_is_unchanged(self):
        raw = "GET /state?op=state 200 0.012"
        self.assertEqual(sanitise_text(raw, {"192.0.2.10": "<h>"}), raw)

    def test_refuses_empty_key(self):
        with self.assertRaises(ValueError):
            sanitise_text("x", {"": "y"})


if __name__ == "__main__":
    unittest.main()
