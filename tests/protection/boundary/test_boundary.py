"""T020: origin disclosure (ISM-1862), transport and application decisions
(ISM-1192) and permitted flows (ISM-0631) on a synthetic origin.

Partial by construction: there is no customer origin, and the host and network
restriction of direct origin access belongs to 001 and is not observed here.
"""
import json
import socket
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "rig"))
from rig import MARKER, Rig  # noqa: E402

ORIGIN = "origin-a.example.test"
SIX = "fd00:2002:b0::10"
CA = "/etc/openwaf/current/trust/site-a.crt"


class Boundary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rig = Rig("boundary")
        cls.addClassCleanup(cls.rig.stop)
        cls.rig.files += ["-f", str(HERE / "compose.yaml")]
        cls.bundle = cls.rig.policy()
        result = cls.rig.activate(cls.sites(), [cls.bundle], "r1", expected="none")
        assert result["result"] == "accepted", result
        cls.rig.start()

    @classmethod
    def sites(cls):
        return [cls.rig.site("site-a"), cls.rig.site("site-b")]

    def disclose(self, header, value):
        status, headers, _, case = self.rig.request("/disclose", headers={"X-Reply-Name": header,
                                                                          "X-Reply-Value": value})
        self.assertEqual(len(self.rig.receipts(case)), 1)
        return headers.get(header)

    def inside(self, address, host="a.example.test", extra=()):
        """One request from within the gateway to its own listener on the given address."""
        target = f"[{address}]" if ":" in address else address
        done = self.rig.compose("exec", "-T", "gateway", "curl", "-gs", "-o", "/dev/null", "-w", "%{http_code}",
                                "--cacert", CA, "--resolve", f"{host}:8443:{target}", *extra,
                                f"https://{host}:8443/", check=False)
        return done.returncode, done.stdout

    # ISM-1862: what the client can learn about the origin.
    def test_origin_redirects_in_any_form_name_only_the_public_host(self):
        for value in (f"https://{ORIGIN}:8443/goat", f"https://{ORIGIN}/goat", f"http://{ORIGIN}:8443/goat",
                      f"http://{ORIGIN}/goat", f"//{ORIGIN}:8443/goat", f"//{ORIGIN}/goat"):
            with self.subTest(value=value):
                self.assertEqual(self.disclose("Location", value), "https://a.example.test/goat")

    def test_an_external_redirect_is_left_alone(self):
        value = "https://login.example.net/start?next=%2Fgoat"
        self.assertEqual(self.disclose("Location", value), value)

    def test_an_origin_cookie_domain_is_replaced_by_the_public_host(self):
        for domain in (ORIGIN, f".{ORIGIN}"):
            with self.subTest(domain=domain):
                got = self.disclose("Set-Cookie", f"s=1; Domain={domain}; Path=/; Secure")
                dot = "." if domain.startswith(".") else ""      # kept by NGINX, same meaning
                self.assertEqual(got, f"s=1; Domain={dot}a.example.test; Path=/; Secure")

    def test_origin_product_headers_and_refusals_disclose_nothing(self):
        for header in ("Server", "X-Powered-By", "X-AspNet-Version"):
            self.assertNotIn("synthetic-secret", self.disclose(header, "synthetic-secret") or "")
        for options in ({"headers": MARKER}, {"method": "PUT"}, {"site": "b.example.test", "sni": "a.example.test"}):
            _, headers, body, _ = self.rig.request("/", **options)
            seen = json.dumps(headers) + body.decode(errors="replace")
            for secret in ("origin-", "SyntheticOrigin", "8443", "nginx/"):
                self.assertNotIn(secret, seen.replace(headers.get("X-Request-Id", "-"), ""), options)

    # ISM-0631: the only permitted flow in is TLS on the published port.
    def test_the_composed_gateway_publishes_one_tls_port_only(self):
        shipped = json.loads(self.rig.compose("config", "--format", "json").stdout)
        fragment = Path(HERE.parents[2] / "deploy/gateway/compose.yaml").read_text()
        self.assertEqual(fragment.count(':443:8443"'), 1)
        self.assertEqual({p["target"] for p in shipped["services"]["gateway"]["ports"]}, {8443})

    def test_readiness_is_not_reachable_from_the_origin_side(self):
        def reach(port):
            return self.rig.compose("exec", "-T", "origin-a", "python3", "-I", "-c",
                                    f"import socket;socket.create_connection(('a.example.test',{port}),3)",
                                    check=False).returncode
        self.assertEqual(reach(8443), 0, "positive control: the listener is reachable from this peer")
        self.assertNotEqual(reach(8081), 0)

    def test_plain_http_reaches_no_origin(self):
        case = "plain-http-case"
        with socket.create_connection(("127.0.0.1", self.rig.url_port), 5) as raw:
            raw.sendall(f"GET / HTTP/1.1\r\nHost: a.example.test\r\nX-Case-Id: {case}\r\n\r\n".encode())
            self.assertIn(b" 400 ", raw.recv(200))
        self.assertEqual(self.rig.receipts(case), [])

    # ISM-1192 and both address families.
    def test_listener_decides_the_same_on_ipv4_and_ipv6(self):
        marker = [a for name, value in MARKER.items() for a in ("-H", f"{name}: {value}")]
        for address in ("127.0.0.1", "::1"):
            with self.subTest(address=address):
                for step, (extra, status, count) in enumerate(
                        (((), "200", 1), (marker, "403", 0), ((), "200", 1))):
                    case = f"family-{address}-{step}"
                    self.assertEqual(self.inside(address, extra=(*extra, "-H", f"X-Case-Id: {case}")), (0, status))
                    self.assertEqual(len(self.rig.receipts(case)), count)
                self.assertNotEqual(self.inside(address, "unknown.example.test")[0], 0)

    def test_an_ipv6_origin_is_verified_and_reached_once(self):
        sites = self.sites()
        sites[0]["origin"]["address"] = SIX
        self.assertEqual(self.rig.activate(sites, [self.bundle], "r-six")["result"], "accepted")
        try:
            status, headers, _, case = self.rig.request("/")
            self.assertEqual((status, len(self.rig.receipts(case))), (200, 1))
            self.assertEqual(self.rig.last_dispatch(headers)["upstream"], f"[{SIX}]:8443")
            self.assertEqual(self.disclose("Location", f"https://[{SIX}]:8443/goat"), "https://a.example.test/goat")
        finally:
            self.rig.activate(self.sites(), [self.bundle], "r-six-restore")


if __name__ == "__main__":
    unittest.main()
