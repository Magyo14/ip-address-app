"""Export helpers: OpenStreetMap links, JSON and a standalone HTML dashboard."""
from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Iterable, Optional


def osm_link(
    lat: Optional[float], lon: Optional[float], zoom: int = 10
) -> Optional[str]:
    """Return an OpenStreetMap URL pinned at (lat, lon), or None."""
    if lat is None or lon is None:
        return None
    return (
        f"https://www.openstreetmap.org/?mlat={lat:.5f}&mlon={lon:.5f}"
        f"#map={zoom}/{lat:.5f}/{lon:.5f}"
    )


def to_json(results: Iterable) -> str:
    return json.dumps([r.to_dict() for r in results], indent=2)


_CSS = (
    "body{font-family:system-ui,sans-serif;background:#0b1220;color:#e5e7eb;"
    "margin:0;padding:2rem}h1{color:#22d3ee}.grid{display:grid;gap:1.5rem;"
    "grid-template-columns:repeat(auto-fit,minmax(320px,1fr))}"
    ".card{background:#111a2e;border:1px solid #1e3a8a;border-radius:12px;"
    "padding:1.25rem}.v4{border-top:4px solid #22c55e}"
    ".v6{border-top:4px solid #d946ef}table{width:100%;border-collapse:collapse}"
    "td{padding:.35rem .25rem;border-bottom:1px solid #1f2a44;vertical-align:top}"
    "td:first-child{color:#facc15;white-space:nowrap;padding-right:1rem}"
    "a{color:#38bdf8}"
)


def to_html(results: Iterable) -> str:
    """Return a self-contained HTML dashboard (all values HTML-escaped)."""
    cards = []
    for r in results:
        link = osm_link(r.latitude, r.longitude)
        map_cell = (
            f'<a href="{html.escape(link)}" target="_blank" rel="noopener">'
            "Open in OpenStreetMap</a>"
            if link
            else "N/A"
        )
        rows = [
            ("Version", f"IPv{r.version}"),
            ("City", r.city),
            ("Region", r.region),
            ("Country", f"{r.country} ({r.country_code})"),
            ("Postal code", r.postal),
            (
                "Coordinates",
                "N/A"
                if r.latitude is None or r.longitude is None
                else f"{r.latitude:.4f}, {r.longitude:.4f}",
            ),
            ("Time zone", f"{r.timezone} (UTC{r.utc_offset})"),
            ("ISP / Organisation", r.org),
            ("ASN", r.asn),
        ]
        body = "".join(
            f"<tr><td>{html.escape(k)}</td><td>{html.escape(v)}</td></tr>"
            for k, v in rows
        )
        body += f"<tr><td>Map</td><td>{map_cell}</td></tr>"
        cards.append(
            f'<section class="card v{r.version}"><h2>{html.escape(r.ip)}</h2>'
            f"<table>{body}</table></section>"
        )
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<title>IP Geolocation &amp; Network Mapper</title><style>{_CSS}</style>"
        "</head><body><h1>IP Geolocation &amp; Network Mapper</h1>"
        f"<div class='grid'>{''.join(cards)}</div></body></html>"
    )


def write_html(results: Iterable, path: str) -> Path:
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(to_html(results), encoding="utf-8")
    return out
