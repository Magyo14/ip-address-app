import json
import unittest

from rich.console import Console

from ipgeo import client, dashboard, exporter
from tests.helpers import IPV4, IPV6, SAMPLE_V4, SAMPLE_V6, FakeResponse, FakeSession


def _results():
    s = FakeSession({
        IPV4: FakeResponse(SAMPLE_V4),
        "4860:4860": FakeResponse(SAMPLE_V6),
    })
    return [client.lookup(IPV4, session=s), client.lookup(IPV6, session=s)]


class DashboardTests(unittest.TestCase):
    def test_table_has_column_per_ip_plus_attribute(self):
        table = dashboard.build_table(_results())
        self.assertEqual(len(table.columns), 3)
        self.assertEqual(table.row_count, len(dashboard.FIELDS))

    def test_render_contains_key_data(self):
        console = Console(record=True, width=160, force_terminal=False)
        dashboard.print_dashboard(_results(), console=console)
        text = console.export_text()
        for needle in ("Mountain View", "IPv4", "IPv6", "AS15169", "openstreetmap"):
            self.assertIn(needle, text)

    def test_empty_results_message_and_warnings(self):
        console = Console(record=True, width=100, force_terminal=False)
        dashboard.print_dashboard([], ["something failed"], console=console)
        text = console.export_text()
        self.assertIn("something failed", text)
        self.assertIn("No addresses could be geolocated", text)


class ExporterTests(unittest.TestCase):
    def test_osm_link(self):
        link = exporter.osm_link(37.4056, -122.0775)
        self.assertIn("mlat=37.40560", link)
        self.assertTrue(link.startswith("https://www.openstreetmap.org/"))

    def test_osm_link_none_without_coordinates(self):
        self.assertIsNone(exporter.osm_link(None, 1.0))

    def test_json_round_trip(self):
        data = json.loads(exporter.to_json(_results()))
        self.assertEqual([d["version"] for d in data], [4, 6])

    def test_html_escapes_untrusted_values(self):
        r = _results()[0]
        evil = client.GeoResult(**{**r.to_dict(), "city": "<script>alert(1)</script>"})
        out = exporter.to_html([evil])
        self.assertNotIn("<script>alert(1)</script>", out)
        self.assertIn("&lt;script&gt;", out)

    def test_write_html(self):
        import pathlib
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            p = exporter.write_html(_results(), f"{d}/sub/report.html")
            text = pathlib.Path(p).read_text(encoding="utf-8")
            self.assertTrue(text.startswith("<!doctype html>"))


if __name__ == "__main__":
    unittest.main()
