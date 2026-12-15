# IP Address Information Tool (IPv4 / IPv6)

**DEVASC Project Activity 3 – Social Coding, Option 2: New Application**
System Integration · Team members: Daniel De Dios, Rohan Zarate, Justin Albelda

A Python command-line application that gives network technicians formatted information
about their current public IP addresses and any other IP address, using free public REST APIs.

## Features

| # | Feature | How it works |
|---|---------|--------------|
| 1 | Show public IPv4 **and** IPv6 address | `api.ipify.org` and `api6.ipify.org` REST APIs |
| 2 | Full connection details: city, region, country, country code, coordinates, time zone, **ISP**, **ASN** | `ipapi.co` REST API |
| 3 | Look up any other IP address (private addresses are detected and analysed locally instead, in both the menu and `--lookup`) | `ipapi.co`, with input validation |
| 4 | Offline address analysis: version, public/private/loopback/multicast, IPv4 class, binary form, IPv6 compressed/exploded, reverse-DNS name | Python `ipaddress` module |
| 5 | Subnet calculator: network, mask, wildcard, broadcast, first/last usable host, host count | Python `ipaddress` module |
| 6 | Export the last result to a timestamped JSON file | `json` module |
| 7 | Export the last result to a timestamped CSV file (menu option 7, or `--lookup IP --csv FILE`) | `csv` module, in `csv_export.py` |
| – | Automatic fallback API if `ipapi.co` is down or rate-limited | `ip-api.com` |
| – | Coloured, boxed table output (disable with `--no-color`) | ANSI escape codes |
| – | Command-line mode for scripting (`--lookup`, `--json`, `--csv`) | `argparse` |

## Installation

Requires Python 3.11 or newer (CI tests 3.11, 3.12 and 3.13) and the `requests` package.

```bash
git clone https://github.com/Magyo14/ip-address-app.git
cd ip-address-app
pip install -r requirements.txt
```

## Usage

```bash
python ip_info.py                         # interactive menu
python ip_info.py --lookup 8.8.8.8        # one lookup, formatted table
python ip_info.py --lookup me --json      # your own details as raw JSON
python ip_info.py --lookup 8.8.8.8 --csv out.csv   # table + CSV file (--csv needs --lookup)
python ip_info.py --lookup 192.168.1.10   # private address: offline analysis, no API call
python ip_info.py --no-color              # plain output (e.g. for Windows cmd)
```

Sample output (`--lookup 8.8.8.8 --no-color`):

```
+----------------+---------------------+
|         DETAILS FOR 8.8.8.8          |
+----------------+---------------------+
| IP Address     | 8.8.8.8             |
| Version        | IPv4                |
| City           | Mountain View       |
| Region         | California          |
| Country        | United States       |
| Country Code   | US                  |
| Postal Code    | 94043               |
| Latitude       | 37.42301            |
| Longitude      | -122.083352         |
| Time Zone      | America/Los_Angeles |
| UTC Offset     | -0800               |
| ISP / Provider | Google LLC          |
| ASN            | AS15169             |
| Data Source    | ipapi.co            |
+----------------+---------------------+
```

The CSV file has the same fields as columns: one header row and one data row.

## Running the tests

```bash
python -m unittest -v
```

The unit tests mock every network call, so they run without internet access.
CI (`.github/workflows/ci.yml`) runs `flake8 . --max-line-length=120` and these tests on every push and pull request to `main`.

## Code structure (for teams continuing the project)

`ip_info.py` is organised in layers, top to bottom:

CSV export lives in its own module, `csv_export.py` (`save_csv()`); JSON export is `save_json()` in `ip_info.py`.

1. **Configuration** – API URLs and timeout. Change an endpoint here only.
2. **`Color`** – ANSI colour codes; `Color.disable()` turns them off.
3. **API layer** – `fetch_json()` is the *only* function that touches the network.
   `get_public_ipv4()`, `get_public_ipv6()` and `get_ip_details()` build on it.
   Each API's response is converted to one standard dictionary by
   `normalize_ipapi()` / `normalize_ip_api()`, so the rest of the app does not care which API answered.
4. **Offline helpers** – `classify_ip()`, `analyze_ip()`, `subnet_info()`.
5. **Output** – `print_table()` prints any dictionary as a table; field names come from `LABELS`.
6. **Menu actions** – one `action_*()` function per menu item; each returns the data it showed so it can be exported.
7. **`interactive()` and `main()`** – the menu loop and command-line arguments.

**To add a new feature:** write an `action_*()` function, add a line to `MENU`, add a branch in
`interactive()`, add any new field names to `LABELS`, and add a unit test in `test_ip_info.py`
(or a `test_<module>.py` file next to a new module, like `test_csv_export.py`).

**To add another API:** write a `normalize_*()` function that returns the standard dictionary keys
and add it to the fallback chain in `get_ip_details()`.

## API notes and limits

- `ipapi.co` free tier: about 1,000 requests/day, no key needed. It returns `{"error": true}` when rate-limited – the app then switches to `ip-api.com` automatically.
- `ip-api.com` free tier uses plain HTTP and allows 45 requests/minute.
- `api6.ipify.org` only answers over IPv6; on IPv4-only networks the app shows "Not available".

## Git workflow

- `main` – stable, reviewed code only. Protected: changes arrive through pull requests.
- `feature/<name>` – one branch per feature/member (e.g. `feature/api-layer`, `feature/subnet-calculator`).
- Every pull request needs one reviewer's approval and passing tests before merge.

## Backlog (future enhancements – Project Activity 4)

See the presentation / rubric for the prioritised list: GUI or web dashboard, map link for coordinates,
batch lookup from a file, ping/traceroute, reverse DNS hostname lookup, WHOIS, history log, VPN/proxy detection.
(CSV export was on this list and is now done – feature 7.)
