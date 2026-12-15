"""REST API client: discover public IPv4/IPv6 addresses and geolocate them.

External services (all consumed over HTTPS):
  * ipify  (api.ipify.org / api6.ipify.org) - returns the caller's public IP
  * ipapi.co                               - returns geolocation JSON for an IP
"""
from __future__ import annotations

import ipaddress
from dataclasses import dataclass, asdict
from typing import Any, Dict, Optional

import requests

IPIFY_URLS = {
    4: "https://api.ipify.org?format=json",
    6: "https://api6.ipify.org?format=json",
}
IPAPI_URL = "https://ipapi.co/{ip}/json/"
TIMEOUT_SECONDS = 8
USER_AGENT = "ipgeo-network-mapper/1.0 (IT26210 DEVASC project)"


class GeoError(Exception):
    """Raised when an API call fails or returns an error payload."""


@dataclass(frozen=True)
class GeoResult:
    """Normalised geolocation record for one IP address."""

    ip: str
    version: int
    city: str
    region: str
    country: str
    country_code: str
    postal: str
    latitude: Optional[float]
    longitude: Optional[float]
    timezone: str
    utc_offset: str
    org: str
    asn: str
    currency: str
    languages: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def validate_ip(value: str) -> str:
    """Return the canonical text form of *value* or raise ValueError.

    Private, loopback, link-local and other non-global addresses cannot be
    geolocated, so they are rejected before any network request is made.
    """
    try:
        addr = ipaddress.ip_address(value.strip())
    except ValueError:
        raise ValueError(f"'{value}' is not a valid IPv4 or IPv6 address")
    if not addr.is_global:
        raise ValueError(
            f"{addr} is not a public (globally routable) address and "
            "cannot be geolocated"
        )
    return str(addr)


def _get_json(url: str, session: Any) -> Dict[str, Any]:
    try:
        resp = session.get(
            url,
            timeout=TIMEOUT_SECONDS,
            headers={"User-Agent": USER_AGENT},
        )
        resp.raise_for_status()
        data = resp.json()
    except requests.exceptions.RequestException as exc:
        raise GeoError(f"Request to {url.split('?')[0]} failed: {exc}") from exc
    except ValueError as exc:  # invalid JSON
        raise GeoError(f"Invalid JSON received from {url.split('?')[0]}") from exc
    if not isinstance(data, dict):
        raise GeoError("Unexpected response format (expected a JSON object)")
    return data


def get_public_ip(version: int, session: Any = requests) -> Optional[str]:
    """Return this machine's public IP of the given version, or None.

    None means the address family is unavailable (e.g. no IPv6 connectivity),
    which is a normal condition rather than an error.
    """
    if version not in IPIFY_URLS:
        raise ValueError("version must be 4 or 6")
    try:
        data = _get_json(IPIFY_URLS[version], session)
    except GeoError:
        return None
    ip = data.get("ip")
    if not ip:
        return None
    try:
        parsed = ipaddress.ip_address(ip)
    except ValueError:
        return None
    return str(parsed) if parsed.version == version else None


def _to_float(value: Any) -> Optional[float]:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _text(value: Any) -> str:
    return "N/A" if value in (None, "") else str(value)


def lookup(ip: str, session: Any = requests) -> GeoResult:
    """Geolocate *ip* using ipapi.co and return a normalised GeoResult."""
    clean_ip = validate_ip(ip)
    data = _get_json(IPAPI_URL.format(ip=clean_ip), session)
    if data.get("error"):
        reason = data.get("reason") or data.get("message") or "unknown error"
        raise GeoError(f"ipapi.co returned an error for {clean_ip}: {reason}")
    return GeoResult(
        ip=_text(data.get("ip", clean_ip)),
        version=ipaddress.ip_address(clean_ip).version,
        city=_text(data.get("city")),
        region=_text(data.get("region")),
        country=_text(data.get("country_name")),
        country_code=_text(data.get("country_code")),
        postal=_text(data.get("postal")),
        latitude=_to_float(data.get("latitude")),
        longitude=_to_float(data.get("longitude")),
        timezone=_text(data.get("timezone")),
        utc_offset=_text(data.get("utc_offset")),
        org=_text(data.get("org")),
        asn=_text(data.get("asn")),
        currency=_text(data.get("currency")),
        languages=_text(data.get("languages")),
    )
