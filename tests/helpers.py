"""Shared fakes so tests never touch the real network."""
import requests


class FakeResponse:
    def __init__(self, payload=None, status=200, bad_json=False):
        self._payload, self.status_code, self._bad_json = payload, status, bad_json

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.exceptions.HTTPError(f"{self.status_code} error")

    def json(self):
        if self._bad_json:
            raise ValueError("not json")
        return self._payload


class FakeSession:
    """Maps URL substrings to FakeResponse objects (or exceptions)."""

    def __init__(self, routes):
        self.routes, self.calls = routes, []

    def get(self, url, **kwargs):
        self.calls.append(url)
        for key, value in self.routes.items():
            if key in url:
                if isinstance(value, Exception):
                    raise value
                return value
        raise AssertionError(f"Unexpected URL requested: {url}")


# Documentation-range addresses are not global, so tests use real public
# resolvers purely as syntactically valid public IPs (no request is sent).
IPV4 = "8.8.8.8"
IPV6 = "2001:4860:4860::8888"

SAMPLE_V4 = {
    "ip": IPV4, "city": "Mountain View", "region": "California",
    "country_name": "United States", "country_code": "US", "postal": "94043",
    "latitude": 37.4056, "longitude": -122.0775, "timezone": "America/Los_Angeles",
    "utc_offset": "-0800", "org": "GOOGLE", "asn": "AS15169",
    "currency": "USD", "languages": "en-US,es-US",
}
SAMPLE_V6 = dict(SAMPLE_V4, ip=IPV6)
