"""Command-line entry point."""
from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from rich.console import Console

from . import __version__
from .client import GeoError, GeoResult, get_public_ip, lookup
from .dashboard import print_dashboard
from .exporter import to_json, write_html


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="ipgeo",
        description="Look up the geographic location of IPv4/IPv6 addresses.",
    )
    p.add_argument(
        "ips",
        nargs="*",
        metavar="IP",
        help="public IP addresses to look up (default: detect your own "
        "public IPv4 and IPv6 addresses)",
    )
    p.add_argument("--json", action="store_true", help="print JSON instead of the dashboard")
    p.add_argument("--html", metavar="FILE", help="also write an HTML dashboard to FILE")
    p.add_argument("--no-color", action="store_true", help="disable coloured output")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def collect(ips: List[str], session=None):
    """Return (results, warnings) for the requested or detected addresses."""
    kwargs = {"session": session} if session is not None else {}
    warnings: List[str] = []
    results: List[GeoResult] = []
    targets = list(ips)
    if not targets:
        for version in (4, 6):
            found = get_public_ip(version, **kwargs)
            if found:
                targets.append(found)
            else:
                warnings.append(f"No public IPv{version} address detected on this connection.")
    for ip in targets:
        try:
            results.append(lookup(ip, **kwargs))
        except (ValueError, GeoError) as exc:
            warnings.append(str(exc))
    return results, warnings


def main(argv: Optional[List[str]] = None, session=None) -> int:
    args = build_parser().parse_args(argv)
    results, warnings = collect(args.ips, session=session)
    console = Console(no_color=args.no_color, highlight=False)
    if args.json:
        for w in warnings:
            print(w, file=sys.stderr)
        print(to_json(results))
    else:
        print_dashboard(results, warnings, console=console)
    if args.html and results:
        path = write_html(results, args.html)
        console.print(f"HTML dashboard written to {path}")
    return 0 if results else 1


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
