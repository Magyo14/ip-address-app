import io
import unittest
from contextlib import redirect_stdout

from ipgeo import cli
from tests.helpers import IPV4, IPV6, SAMPLE_V4, SAMPLE_V6, FakeResponse, FakeSession


class CliTests(unittest.TestCase):
    def test_autodetect_both_families(self):
        s = FakeSession({
            "api.ipify.org": FakeResponse({"ip": IPV4}),
            "api6.ipify.org": FakeResponse({"ip": IPV6}),
            "ipapi.co/8.8.8.8": FakeResponse(SAMPLE_V4),
            "ipapi.co/2001": FakeResponse(SAMPLE_V6),
        })
        results, warnings = cli.collect([], session=s)
        self.assertEqual(len(results), 2)
        self.assertEqual(warnings, [])

    def test_ipv6_missing_is_a_warning_not_a_crash(self):
        import requests
        s = FakeSession({
            "api.ipify.org": FakeResponse({"ip": IPV4}),
            "api6.ipify.org": requests.exceptions.ConnectionError("down"),
            "ipapi.co": FakeResponse(SAMPLE_V4),
        })
        results, warnings = cli.collect([], session=s)
        self.assertEqual(len(results), 1)
        self.assertIn("IPv6", warnings[0])

    def test_invalid_ip_reported(self):
        results, warnings = cli.collect(["999.1.1.1"], session=FakeSession({}))
        self.assertEqual(results, [])
        self.assertIn("not a valid", warnings[0])

    def test_main_json_exit_code_zero(self):
        s = FakeSession({"ipapi.co": FakeResponse(SAMPLE_V4)})
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli.main([IPV4, "--json"], session=s)
        self.assertEqual(code, 0)
        self.assertIn('"city": "Mountain View"', buf.getvalue())

    def test_main_exit_code_one_when_nothing_found(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(cli.main(["10.0.0.1", "--json"], session=FakeSession({})), 1)


if __name__ == "__main__":
    unittest.main()
