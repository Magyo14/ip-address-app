"""Colour table-based terminal dashboard built with the *rich* library."""
from __future__ import annotations

from typing import Iterable, List, Optional

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from .client import GeoResult
from .exporter import osm_link

FIELDS = [
    ("Version", lambda r: f"IPv{r.version}"),
    ("City", lambda r: r.city),
    ("Region", lambda r: r.region),
    ("Country", lambda r: f"{r.country} ({r.country_code})"),
    ("Postal code", lambda r: r.postal),
    ("Coordinates", lambda r: _coords(r)),
    ("Time zone", lambda r: f"{r.timezone} (UTC{r.utc_offset})"),
    ("ISP / Organisation", lambda r: r.org),
    ("ASN", lambda r: r.asn),
    ("Map", lambda r: osm_link(r.latitude, r.longitude) or "N/A"),
]


def _coords(r: GeoResult) -> str:
    if r.latitude is None or r.longitude is None:
        return "N/A"
    return f"{r.latitude:.4f}, {r.longitude:.4f}"


def build_table(results: Iterable[GeoResult]) -> Table:
    """Return a rich Table with one column per IP address."""
    results = list(results)
    table = Table(
        title="IP Geolocation & Network Mapper",
        title_style="bold bright_cyan",
        header_style="bold white on blue",
        border_style="bright_blue",
        show_lines=True,
    )
    table.add_column("Attribute", style="bold yellow", no_wrap=True)
    for r in results:
        style = "green" if r.version == 4 else "magenta"
        table.add_column(r.ip, style=style, overflow="fold")
    for label, getter in FIELDS:
        table.add_row(label, *[getter(r) for r in results])
    return table


def print_dashboard(
    results: List[GeoResult],
    warnings: Optional[List[str]] = None,
    console: Optional[Console] = None,
) -> None:
    """Print the dashboard (and any warnings) to the console."""
    console = console or Console()
    for message in warnings or []:
        console.print(f"[bold yellow]![/bold yellow] {message}")
    if not results:
        console.print(
            Panel("No addresses could be geolocated.", style="bold red")
        )
        return
    console.print(build_table(results))
