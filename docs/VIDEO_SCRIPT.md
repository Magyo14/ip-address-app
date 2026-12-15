# Video Pitch & Live Demo Script — Group 3 "Yellow Submarine"
**Project:** IP Geolocation and Network Mapper  **Target length:** 8:00–9:00 (limit 5–10 min)
**Rule from the rubric:** *every member* presents their technical role, code contributions, Agile workflow, and the live demo is real.
Replace everything in [brackets] with your real details. Rehearse once; speak in your own words — these are prompts, not lines to read.

## Before recording (10-minute prep)
- [ ] Terminal font size 18+, dark theme, window ~120 columns wide so the table doesn't wrap.
- [ ] `source .venv/bin/activate`, run `python main.py` once to confirm internet/IPv6 works. **If your network has no IPv6, say so on camera** — the tool shows a warning, which is itself a good demo of error handling. Using a phone hotspot sometimes gives IPv6.
- [ ] Tabs open: GitHub repo, commit history, Jenkins job (green stage view), `output/report.html`.
- [ ] Do a green Jenkins build *before* recording, then trigger one more live with a tiny commit if time allows.
- [ ] Screen-record with camera on (OBS / Zoom / Meet). Export MP4 or upload **Unlisted** to YouTube/Vimeo and test the link in a private window.

## Run of show
| Time | Speaker | Section | Show on screen |
|---|---|---|---|
| 0:00–0:45 | Member 1 (Daniel) | Intro: team, topic, problem, objectives | Title slide / README top |
| 0:45–1:30 | Member 1 | Architecture overview | Figure 1 from report or README diagram |
| 1:30–3:30 | Member 2 | Technical role: REST client — code walkthrough | `ipgeo/client.py` |
| 3:30–4:30 | Member 3 | Technical role: dashboard + exporters | `dashboard.py`, `exporter.py` |
| 4:30–6:30 | Any / each in turn | **Live demo** | Terminal, browser |
| 6:30–7:30 | Member 3 | Testing + Jenkins CI/CD | pytest run, Jenkins stage view |
| 7:30–8:15 | Member 1 | Agile/Scrum workflow + GitHub | Backlog table (report 4.1), commit history |
| 8:15–8:45 | All | Challenges, learnings, future work, thanks | Slide / README |

## Talking points per section
**Intro (Member 1).** "Good day, we are Group 3, Yellow Submarine, from [section]. Our DEVASC capstone is the IP Geolocation and Network Mapper. Problem: engineers need to know where an IP address is and who runs it, for both IPv4 and IPv6, and doing it by hand in a browser doesn't automate. Our tool does it from the command line using REST APIs over HTTPS and shows a colour dashboard." State the 5 objectives in one breath: REST integration, robustness, dashboard, unit tests, Scrum + Jenkins.

**Architecture (Member 1).** CLI → REST client → GeoResult → dashboard/exporters; external APIs ipify (my IPv4/IPv6) and ipapi.co (location); GitHub → Jenkins on every push.

**REST client (Member 2)** — open `client.py` and walk through:
1. `validate_ip` — uses `ipaddress`; rejects private/loopback so no useless API calls.
2. `_get_json` — timeout, `raise_for_status`, converts every failure into `GeoError`.
3. `get_public_ip(4|6)` — api.ipify.org vs api6.ipify.org; returns None when a family is unavailable.
4. `lookup` — ipapi.co call, handles `{"error": true}` payload, normalises into `GeoResult`.
Say who wrote what: "[I implemented …]".

**Dashboard + export (Member 3)** — `build_table` (one column per IP, green IPv4/magenta IPv6), `osm_link`, `to_html` with `html.escape` (mention XSS test).

**Live demo (2 minutes — keep commands short)**
```bash
python main.py                                   # my real IPv4 + IPv6 side by side
python main.py 8.8.8.8 2001:4860:4860::8888      # two known addresses
python main.py 192.168.1.1                       # error handling: private address rejected
python main.py not-an-ip                         # error handling: invalid input
python main.py 1.1.1.1 --html output/report.html # then open the HTML in the browser, click the map link
python main.py 1.1.1.1 --json                    # machine-readable output
```
Narrate what the viewer is seeing: city/region/country, coordinates, time zone, ISP and ASN; open the OSM link.
(Optional resilience demo: turn off Wi-Fi and run again to show a clean error, not a crash.)

**Testing + CI/CD (Member 3)** — run `pytest -v` → "30 passed". Explain mocked HTTP (no network needed). Show Jenkinsfile stages: Checkout → Setup → Lint → Unit Tests → Smoke Test → JUnit report. Show the job's *Poll SCM* trigger (every 2 minutes), then the green stage view. If possible, push a tiny commit live and show the build starting. Mention the GitHub Actions workflow runs on Python 3.10–3.12.

**Agile (Member 1, others add one sentence)** — 3 sprints of about ten days (14 Nov – 15 Dec 2026); backlog of user stories (report section 4.1); stand-up check-ins in the group chat; review + retrospective; branch per feature, PR with review, CI must be green before merge. Show one real PR and the commit graph with *all* members' commits.

**Close (all).** One learning each. Future work: caching/retry and fallback provider, web dashboard with interactive map, traceroute mapping, Webex notification stage, Docker. Say the repo URL.

## YouTube/Vimeo description (paste and edit)
```
IT26210 DEVASC Alternative Assessment — Group 3 "Yellow Submarine"
IP Geolocation and Network Mapper (Python, REST APIs, GitHub, Jenkins CI/CD)
Members: Daniel Elauria De Dios, [Member 2], [Member 3]
GitHub repository: https://github.com/Magyo14/ip-address-app
```

## Final submission checklist
- [ ] Repo is **public**; README renders; repo URL is on the report cover + Appendix A and in the video description.
- [ ] Every member has real commits (rubric asks for individual code contributions).
- [ ] Report: all yellow [placeholders] replaced; screenshots inserted (Figures 3–7); roles table matches the video; sprint dates real; re-export to PDF.
- [ ] Jenkins is actually set up and the stage view screenshot is real.
- [ ] Check the assignment PDF/rubric once more for page limits, file naming and the submission date.
