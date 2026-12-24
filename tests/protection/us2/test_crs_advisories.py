"""Shipped-rule regression for a fixable rule-set advisory, on the live gateway.

GHSA-pp34-c549-grgj, fixed in CRS 4.25.3: the PHP upload rule (933110) did not
match a file name with a colon suffix. In 4.25.2 the multipart header rule 922130
still denied the request, so this asserts that the upload rule itself now matches.
Synthetic origin only.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig"))
from rig import Rig  # noqa: E402


def upload(name):
    body = (f'--edge\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\n'
            "Content-Type: text/plain\r\n\r\nsynthetic\r\n--edge--\r\n").encode()
    return body, {"Content-Type": "multipart/form-data; boundary=edge"}


class Advisories(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rig = Rig("us2")
        cls.addClassCleanup(cls.rig.stop)
        sites = [cls.rig.site("site-a"), cls.rig.site("site-b")]
        result = cls.rig.activate(sites, [cls.rig.policy()], "r1", expected="none")
        assert result["result"] == "accepted", result
        cls.rig.start()

    def send(self, name):
        body, headers = upload(name)
        status, response, _, case = self.rig.request("/upload", method="POST", body=body, headers=headers)
        return status, response, case

    def test_stream_suffix_does_not_bypass_the_script_upload_rule(self):
        status, _, case = self.send("report.txt")
        self.assertEqual((status, len(self.rig.receipts(case))), (200, 1), "legitimate control")
        status, response, case = self.send("synthetic.php:x")
        self.assertEqual((status, self.rig.receipts(case)), (403, []))
        self.assertIn(933110, self.rig.rules(response["X-Request-Id"]))
        status, _, case = self.send("report.txt")
        self.assertEqual((status, len(self.rig.receipts(case))), (200, 1), "control after the denial")


if __name__ == "__main__":
    unittest.main()
