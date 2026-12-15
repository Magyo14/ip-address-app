# Video Script & Presentation Flow — Group 3 "Yellow Submarine"
**Project:** IP Geolocation and Network Mapper · **Course:** IT26210 (DEVASC) Alternative Assessment · **Instructor:** Ian Luna
**Length:** aim for 8–9 minutes (limit 5–10) · **No slides:** everything shown is the real repo, code, terminal, browser and Jenkins.

**Rule:** every member presents their role, their part of the code, and the team workflow, and the demo is live.

| Member | Role | Presents |
|---|---|---|
| Daniel Elauria De Dios | Project Lead / Scrum Master | Intro, architecture, Agile workflow |
| Justin Carl Albelda | Lead Developer – API Integration | REST client (`ipgeo/client.py`) |
| Rohan Zarate | QA & CI/CD Engineer / UI Developer | Dashboard + exports, live demo, tests, Jenkins |

## How we record (Discord)
- **Rohan records and runs the screen** for the whole video. Daniel and Justin join the Discord voice channel from their phones and speak their parts.
- Rohan **Shares Screen** in Discord (pick "Screen", not one window) so Daniel and Justin can see what is shown and know when to talk.
- **Discord cannot record by itself**, so Rohan records with **OBS Studio** (free, obsproject.com). Xbox Game Bar (Win+Alt+R) is not suitable: it records only one app window and stops when you switch windows.
- **Rohan wears headphones**, so teammates' voices are recorded once (through Desktop Audio) and not picked up again by the mic as an echo.
- If something breaks mid-take, pause, fix, and redo just that section; OBS can pause and resume.

## Set up OBS once (Rohan, ~10 minutes)
1. Install OBS Studio and open it. Skip or cancel the auto-configuration wizard.
2. **Sources → + → Display Capture** → choose your main screen → OK.
3. Check the **Audio Mixer** shows **Desktop Audio** (Discord voices) and **Mic/Aux** (your voice). Speak and play a Discord sound: both bars should move.
4. **Settings → Output:** Recording Path = a folder you can find (e.g. `Videos`); Recording Format = **MP4**.
5. Do a 20-second test recording with a teammate talking on Discord, and play it back to check both voices are clear.
6. Optional: to show the team's cameras, turn on video in Discord and add **Sources → + → Window Capture → Discord** as a small box in a corner.

## Before recording (Rohan, ~10 minutes)
1. Start Jenkins: double-click `C:\Users\LENOVO\jenkins\start-jenkins.cmd`, wait ~30 s, open http://localhost:8080 and check the `ip-address-app` job is green.
2. Open a terminal in the project folder and run:
   ```powershell
   cd C:\Users\LENOVO\Desktop\coding\ip-address-app
   .venv\Scripts\activate
   python main.py 8.8.8.8          # quick check that the internet and API work
   ```
3. Make the terminal font big (Ctrl + scroll, ~18pt) and the window wide enough that the table does not wrap.
4. Open these and keep them ready to switch to (in this order):
   - **Browser tab 1:** https://github.com/Magyo14/ip-address-app (README top)
   - **VS Code:** `docs/fig1_architecture.png`, `ipgeo/client.py`, `ipgeo/dashboard.py`, `ipgeo/exporter.py`, `Jenkinsfile`
   - **Terminal** (venv active)
   - **Browser tab 2:** http://localhost:8080/job/ip-address-app/ (Jenkins)
   - **Browser tab 3:** https://github.com/Magyo14/ip-address-app/commits/main
5. Close notifications, Messenger, and anything personal on screen. In Discord, turn on **Do Not Disturb** so pop-ups don't appear in the recording.
6. Join the Discord voice channel, start Screen Share, then press **Start Recording** in OBS.

## Presentation flow at a glance

| # | Time | Speaker | On screen |
|---|---|---|---|
| 1 | 0:00–0:45 | Daniel | GitHub repo page, README top |
| 2 | 0:45–1:30 | Daniel | `docs/fig1_architecture.png` |
| 3 | 1:30–3:15 | Justin | `ipgeo/client.py` in VS Code |
| 4 | 3:15–4:15 | Rohan | `ipgeo/dashboard.py`, then `ipgeo/exporter.py` |
| 5 | 4:15–6:30 | Rohan | Terminal live demo, then the HTML report in the browser |
| 6 | 6:30–7:30 | Rohan | Terminal `pytest -v`, then `Jenkinsfile`, then Jenkins job page |
| 7 | 7:30–8:15 | Daniel | GitHub commit history; report section 4.1 backlog table |
| 8 | 8:15–8:45 | All | README top again |

## What to say, section by section
Speak in your own words; these are prompts, not lines to read word for word.

### 1. Intro — Daniel (README top)
"Good day, Sir Ian. We are Group 3, Yellow Submarine: I'm Daniel, our project lead; with me are Justin, our API developer, and Rohan, our QA and CI/CD engineer. Our project is the **IP Geolocation and Network Mapper**.
The problem: network engineers often need to know where an IP address is and who owns it — for both IPv4 and IPv6 — and checking that by hand in a browser is slow and can't be automated. Our tool does it from the command line using REST APIs over HTTPS and shows the result in a colour dashboard."
Objectives in one breath: REST API integration, robust error handling, a dashboard with map links, automated unit tests, and an Agile workflow with a Jenkins CI/CD pipeline.

### 2. Architecture — Daniel (architecture figure)
"The user runs the CLI. Our REST client calls **ipify** to find the computer's public IPv4 and IPv6 address, and **ipapi.co** to geolocate an address. The JSON answer is turned into one standard record, which our dashboard prints as a table and our exporters save as JSON or an HTML page with an OpenStreetMap link. Every push to GitHub is built and tested automatically by Jenkins and by GitHub Actions."
Hand-off: "Justin will show how the API part works."

### 3. REST client — Justin (`ipgeo/client.py`)
"My part is the REST client — the only code that talks to the internet." Scroll to each function as you mention it:
1. `validate_ip` — uses Python's `ipaddress` module; rejects invalid input and private or loopback addresses **before** any request is sent, because those can't be geolocated.
2. `_get_json` — every request uses HTTPS with an 8-second timeout; any network error, HTTP error or bad JSON becomes one `GeoError`, so the app never crashes.
3. `get_public_ip` — asks api.ipify.org for IPv4 and api6.ipify.org for IPv6; returns nothing if the network has no IPv6.
4. `lookup` — calls ipapi.co, handles its rate-limit error message, and fills the `GeoResult` record; missing fields show as "N/A".
Hand-off: "Rohan will show how we display the results."

### 4. Dashboard and exports — Rohan (`dashboard.py`, `exporter.py`)
"My part is how results are shown and checked." In `dashboard.py`: `build_table` makes one column per IP so IPv4 and IPv6 can be compared side by side — IPv4 in green, IPv6 in magenta. In `exporter.py`: `osm_link` builds the map link, and `to_html` writes a standalone HTML dashboard where every value goes through `html.escape`, so data from the API can't inject scripts — we have a test that proves this.

### 5. Live demo — Rohan, solo (terminal, then browser)
Type each command, wait for the result, then say the line. Point at the screen with the mouse as you name each field. Results come live from the API, so read out what is actually on screen if a value differs slightly.

**Opening line**
"Now I'll show the tool working live. Everything you'll see comes from real API calls made right now."

**Step 1 — Detect my own public IP**
```powershell
python main.py
```
"With no arguments, the tool detects this computer's own public IP addresses using the ipify API, then geolocates them with ipapi.co. Here you can see the city, region, country, coordinates, time zone, our internet provider and its ASN, plus a map link. Notice the yellow warning: our connection has no IPv6, so the tool reports that clearly instead of crashing. That's our error handling at work."
(This shows your real area and ISP. If you don't want that in the video, skip Step 1 and say the IPv6 line during Step 2.)

**Step 2 — IPv4 and IPv6 side by side**
```powershell
python main.py 8.8.8.8 2001:4860:4860::8888
```
"I can also look up any public address. These are Google's public DNS servers: one IPv4 address and one IPv6 address. Each address gets its own column, IPv4 in green and IPv6 in magenta, so they're easy to compare. Both are located in Mountain View, California, owned by Google, ASN 15169. So even though our own connection has no IPv6, the tool can still look up IPv6 addresses."

**Step 3 — Private address**
```powershell
python main.py 192.168.1.1
```
"Now a private address, the kind used inside a home or office network. It can't be located on the internet, so the tool rejects it before sending any request, shows a clear message, and doesn't crash."

**Step 4 — Invalid input**
```powershell
python main.py not-an-ip
```
"And if I type something that isn't an IP address at all, the input validation catches it and tells the user exactly what's wrong."

**Step 5 — HTML dashboard with map link**
```powershell
python main.py 1.1.1.1 --html output/report.html
start output\report.html
```
"With the --html option, the result is also saved as a standalone web page. This is Cloudflare's public DNS address." Switch to the browser: "Here's the HTML dashboard: one card per address with the same details. If I click Open in OpenStreetMap..." click it "...it opens a map pinned at the location. Every value on this page is escaped, so data coming from the API can't inject scripts into the page."

**Step 6 — JSON output**
```powershell
python main.py 1.1.1.1 --json
```
Switch back to the terminal: "Finally, --json gives machine-readable output, so other scripts and automation tools can use our results directly. That's the core of a DevNet tool: it's not just for people, it can be part of an automated workflow."

**Hand-off to Section 6**
"Next, I'll show how we make sure all of this keeps working: our tests and CI/CD pipeline."

### 6. Testing and CI/CD — Rohan (terminal, Jenkinsfile, Jenkins)
1. Run `pytest -v` → "**30 passed**. The tests use a fake HTTP session, so they never need the internet and always give the same result."
2. Open `Jenkinsfile`: "Our pipeline has five stages: Checkout, Setup Environment, Lint with flake8, Unit Tests with pytest, and a Smoke Test that starts the app. Test results are published to Jenkins."
3. Switch to the Jenkins tab: show the **Stage View** (all green) and the **Test Result Trend** (30 passing). "Jenkins runs on our machine and checks GitHub every two minutes, so every new commit is built automatically — you can see builds started by an SCM change. GitHub Actions also runs the same lint and tests on Python 3.10 to 3.12."

### 7. Agile workflow — Daniel (GitHub commits, report section 4.1)
"We worked in three sprints between November 14 and December 15. Our backlog was a list of user stories — detect my IP, geolocate any IP, handle bad input, dashboard, exports, tests, CI, README — and we tracked them in our group chat with short stand-up check-ins. Each member owned one part, as you saw. All code lives on GitHub, and every change is checked by Jenkins and GitHub Actions before we count it as done."
Show the commit history tab. Keep this factual: show what is on GitHub.

### 8. Closing — everyone, one or two sentences each (README top)
- **Daniel:** "As project lead, I learned that splitting the work into clear parts — the API client, the dashboard, and the tests and pipeline — with one owner each, and keeping each sprint small, made it much easier to finish on time and know who to ask when something broke."
- **Justin:** "Working on the REST client taught me that you can't trust an external API to always answer: requests can time out, get rate-limited, return an error inside the JSON, or send bad data. So I learned to validate the input before calling the API and to turn every failure into a clear message instead of a crash."
- **Rohan:** "I learned that automated tests and CI catch problems before anyone else sees them. Setting up Jenkins showed me how a pipeline turns every push into a lint, test and smoke-test run, and our connection having no IPv6 showed why the app must handle missing features gracefully — and why we test with fake API responses instead of the real internet."
- **Daniel ends:** "For future work, we'd add caching and a backup geolocation provider, a web dashboard with an interactive map, and traceroute mapping. Our repository is github.com/Magyo14/ip-address-app. Thank you, Sir Ian."

## After recording
1. Watch it once: check every member speaks, the sound is clear, and the length is 5–10 minutes.
2. Upload to YouTube as **Unlisted**, test the link in a private window.
3. Description:
   ```
   IT26210 DEVASC Alternative Assessment — Group 3 "Yellow Submarine"
   IP Geolocation and Network Mapper (Python, REST APIs, GitHub, Jenkins CI/CD)
   Members: Daniel Elauria De Dios, Justin Carl Albelda, Rohan Zarate
   GitHub repository: https://github.com/Magyo14/ip-address-app
   ```
4. Send the link so it can go into the report (Appendix A), then rebuild and submit the report PDF.
