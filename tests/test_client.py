import unittest

import requests

from ipgeo import client
from tests.helpers import (IPV4, IPV6, SAMPLE_V4, SAMPLE_V6, FakeResponse,
                           FakeSession)


class ValidateIpTests(unittest.TestCase):
    def test_accepts_public_ipv4(self):
        self.assertEqual(client.validate_ip(IPV4), IPV4)

    def test_accepts_and_canonicalises_ipv6(self):
        self.assertEqual(
            client.validate_ip("2001:4860:4860:0:0:0:0:8888"), IPV6
        )

    def test_rejects_garbage(self):
        with self.assertRaises(ValueError):
            client.validate_ip("not-an-ip")

    def test_rejects_private_and_loopback(self):
        for bad in ("192.168.1.10", "10.0.0.1", "127.0.0.1", "::1", "fe80::1"):
            with self.subTest(ip=bad), self.assertRaises(ValueError):
                client.validate_ip(bad)


class GetPublicIpTests(unittest.TestCase):
    def test_returns_ipv4(self):
        s = FakeSession({"api.ipify.org": FakeResponse({"ip": IPV4})})
        self.assertEqual(client.get_public_ip(4, session=s), IPV4)

    def test_returns_ipv6(self):
        s = FakeSession({"api6.ipify.org": FakeResponse({"ip": IPV6})})
        self.assertEqual(client.get_public_ip(6, session=s), IPV6)

    def test_none_when_family_unavailable(self):
        err = requests.exceptions.ConnectionError("no route")
        s = FakeSession({"api6.ipify.org": err})
        self.assertIsNone(client.get_public_ip(6, session=s))

    def test_none_when_wrong_family_returned(self):
        s = FakeSession({"api6.ipify.org": FakeResponse({"ip": IPV4})})
        self.assertIsNone(client.get_public_ip(6, session=s))

    def test_invalid_version(self):
        with self.assertRaises(ValueError):
            client.get_public_ip(5)


class LookupTests(unittest.TestCase):
    def test_parses_ipv4_payload(self):
        s = FakeSession({"ipapi.co": FakeResponse(SAMPLE_V4)})
        r = client.lookup(IPV4, session=s)
        self.assertEqual((r.city, r.country_code, r.version), ("Mountain View", "US", 4))
        self.assertAlmostEqual(r.latitude, 37.4056)
        self.assertTrue(s.calls[0].startswith("https://"))  # HTTPS only

    def test_parses_ipv6_payload(self):
        s = FakeSession({"ipapi.co": FakeResponse(SAMPLE_V6)})
        self.assertEqual(client.lookup(IPV6, session=s).version, 6)

    def test_api_error_payload_raises(self):
        s = FakeSession({"ipapi.co": FakeResponse({"error": True, "reason": "RateLimited"})})
        with self.assertRaisesRegex(client.GeoError, "RateLimited"):
            client.lookup(IPV4, session=s)

    def test_http_error_raises(self):
        s = FakeSession({"ipapi.co": FakeResponse({}, status=429)})
        with self.assertRaises(client.GeoError):
            client.lookup(IPV4, session=s)

    def test_invalid_json_raises(self):
        s = FakeSession({"ipapi.co": FakeResponse(bad_json=True)})
        with self.assertRaises(client.GeoError):
            client.lookup(IPV4, session=s)

    def test_timeout_raises(self):
        s = FakeSession({"ipapi.co": requests.exceptions.Timeout("slow")})
        with self.assertRaises(client.GeoError):
            client.lookup(IPV4, session=s)

    def test_missing_fields_become_na(self):
        s = FakeSession({"ipapi.co": FakeResponse({"ip": IPV4})})
        r = client.lookup(IPV4, session=s)
        self.assertEqual(r.city, "N/A")
        self.assertIsNone(r.latitude)

    def test_private_ip_never_hits_network(self):
        s = FakeSession({})
        with self.assertRaises(ValueError):
            client.lookup("192.168.0.1", session=s)
        self.assertEqual(s.calls, [])


if __name__ == "__main__":
    unittest.main()
