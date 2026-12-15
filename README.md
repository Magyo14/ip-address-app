# IP Geolocation & Network Mapper

> **IT26210 (DEVASC) Alternative Assessment — Group 3 "Yellow Submarine"**
> A Python command-line tool that discovers your public **IPv4 and IPv6** addresses (or any
> public IP you supply), geolocates them through REST APIs over HTTPS, and presents the result
> in a colour table dashboard, a JSON document, and a shareable HTML dashboard with a map link.
> Every commit is built and tested automatically by a **Jenkins CI/CD pipeline**
> (plus a GitHub Actions workflow).

![Python](https://img.shields.io/badge/python-3.10%2B-blue) ![Tests](https://img.shields.io/badge/tests-30%20passing-brightgreen) ![CI](https://img.shields.io/badge/CI-Jenkins%20%2B%20GitHub%20Actions-orange)

## Table of contents
1. [Features](#features) 2. [How it works](#how-it-works) 3. [Installation](#installation)
4. [Usage](#usage) 5. [Testing](#testing) 6. [CI/CD pipeline](#cicd-pipeline)
7. [Project structure](#project-structure) 8. [Team & Agile process](#team--agile-process)
9. [Limitations](#limitations) 10. [References](#references)

## Features
- Detects the machine's public **IPv4** and **IPv6** addresses (ipify API).
- Geolocates any public address (ipapi.co API): city, region, country, postal code,
  coordinates, time zone, ISP/organisation and ASN.
- **Colour, table-based terminal dashboard** (`rich`) — IPv4 in green, IPv6 in magenta.
- **Network map link** (OpenStreetMap pin) for every address.
- Exports: `--json` for machines, `--html` for a standalone, dark-themed dashboard.
- Input validation (`ipaddress` module): private, loopback and link-local addresses are rejected
  *before* any request is made.
- Graceful failure handling: no IPv6 connectivity, timeouts, HTTP errors, rate limiting and
  malformed JSON never crash the tool.
- All network traffic uses **HTTPS** with request timeouts.
- 30 unit tests using mocked HTTP sessions (no network needed).

## How it works
```
 CLI (argparse) ──► client.py ──HTTPS──► api.ipify.org / api6.ipify.org  (my public IPv4 / IPv6)
        │               │
        │               └──────HTTPS──► ipapi.co/{ip}/json/               (geolocation JSON)
        ▼
  GeoResult dataclass ──► dashboard.py (rich table)
                      ├─► exporter.py  (JSON, HTML, OpenStreetMap link)
                      └─► GitHub ─► Jenkins (build + lint + pytest) on every commit
```

## Installation
```bash
git clone https://github.com/Magyo14/ip-address-app.git
cd ip-address-app
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```
Requires Python 3.10 or newer. No API key is needed for the free ipapi.co tier.

## Usage
```bash
python main.py                         # detect and show my own IPv4 + IPv6
python main.py 8.8.8.8                 # look up one address
python main.py 8.8.8.8 2001:4860:4860::8888   # IPv4 and IPv6 side by side
python main.py 1.1.1.1 --html output/report.html   # also save an HTML dashboard
python main.py 1.1.1.1 --json          # machine-readable output
python main.py --no-color              # plain output (logs, screen readers)
```
Exit code is `0` if at least one address was geolocated, otherwise `1`.

## Testing
```bash
pip install -r requirements-dev.txt
pytest -v                  # or: python -m unittest discover -s tests -t .
flake8 ipgeo tests main.py --max-line-length=100
```
| Module | What the tests prove |
|---|---|
| `client` | IP validation, ipify/ipapi parsing, IPv4 + IPv6, error payloads, HTTP errors, timeouts, invalid JSON, missing fields, private IPs never reach the network |
| `dashboard` | One table column per IP, all key data rendered, empty-result handling |
| `exporter` | OSM link, JSON round-trip, HTML output is escaped (XSS-safe), file writing |
| `cli` | Auto-detection, IPv6-unavailable warning, invalid input, exit codes |

## CI/CD pipeline
The `Jenkinsfile` defines a declarative pipeline. Jenkins **polls GitHub every 2 minutes** and builds each new commit:

`Checkout → Setup Environment (venv + deps) → Lint (flake8) → Unit Tests (pytest, JUnit XML) → Smoke Test (CLI)`

Test results are published in Jenkins through the `junit` step. A second pipeline
(`.github/workflows/ci.yml`) runs the same checks on Python 3.10–3.12 using GitHub Actions.

**Jenkins setup (once):**
1. Start Jenkins (`java -jar jenkins.war --httpPort=8080`) and install the suggested plugins.
   The agent needs Python 3.10+ on its `PATH`; the pipeline runs on Linux (`sh`) and Windows (`bat`) agents.
2. New Item → **Pipeline** → *Pipeline script from SCM* → Git → `https://github.com/Magyo14/ip-address-app.git`,
   branch `*/main`, script path `Jenkinsfile`.
3. Click **Build Now** once. After that Jenkins polls GitHub every 2 minutes, so each push starts a build
   (no webhook needed, which suits a Jenkins running on a laptop).

## Project structure
```
ipgeo/            application package (client, dashboard, exporter, cli)
tests/            unit tests + shared fakes
main.py           launcher
Jenkinsfile       Jenkins CI/CD pipeline
.github/workflows GitHub Actions workflow
docs/             report and video script
```

## Team & Agile process
| Member | Role |
|---|---|
| Daniel De Dios | _Replace with role, e.g. Scrum Leader_ |
| _Member 2_ | _e.g. Lead Python Developer (API integration)_ |
| _Member 3_ | _e.g. QA / CI-CD Engineer (tests + Jenkins)_ |

Work is organised in Scrum sprints with a product backlog on GitHub Projects (Kanban board),
feature branches (`feature/<name>`), pull requests with at least one peer review, and `main`
protected by the CI status check. _Update this section with your real sprint dates and board link._

## Limitations
- Uses the free ipapi.co tier, which is rate limited (see provider's current limits).
- IP geolocation is approximate (typically city-level); VPNs, proxies and mobile carriers can
  place an address far from the real user.
- Private/internal addresses cannot be located; there is no offline database.
- Terminal and static HTML only; no live interactive map or web server.

## References
- ipapi.co API documentation — https://ipapi.co/api/
- ipify API — https://www.ipify.org/
- Python `ipaddress`, `unittest`, `argparse` documentation — https://docs.python.org/3/
- Requests — https://requests.readthedocs.io/ · Rich — https://rich.readthedocs.io/
- Jenkins Pipeline — https://www.jenkins.io/doc/book/pipeline/
- GitHub flow — https://docs.github.com/en/get-started/using-github/github-flow
- Full literature review: see `docs/` report.
