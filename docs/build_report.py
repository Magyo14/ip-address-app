import re
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image,
                                PageBreak, Table, TableStyle, Preformatted, KeepTogether, NextPageTemplate)
from reportlab.platypus.tableofcontents import TableOfContents

FONT, BOLD, ITAL = "Times-Roman", "Times-Bold", "Times-Italic"
body = ParagraphStyle("body", fontName=FONT, fontSize=12, leading=14.4, alignment=TA_JUSTIFY, spaceAfter=6)
cell = ParagraphStyle("cell", parent=body, fontSize=10.5, leading=12.5, alignment=TA_LEFT, spaceAfter=0)
cellb = ParagraphStyle("cellb", parent=cell, fontName=BOLD)
h1 = ParagraphStyle("h1", fontName=BOLD, fontSize=16, leading=19, spaceBefore=6, spaceAfter=8)
h2 = ParagraphStyle("h2", fontName=BOLD, fontSize=13, leading=16, spaceBefore=8, spaceAfter=4)
cap = ParagraphStyle("cap", parent=body, fontName=ITAL, fontSize=11, alignment=TA_CENTER, spaceAfter=10)
bullet = ParagraphStyle("bullet", parent=body, leftIndent=18, bulletIndent=4, spaceAfter=3)
ref = ParagraphStyle("ref", parent=body, leftIndent=22, firstLineIndent=-22, alignment=TA_LEFT, spaceAfter=4)
title = ParagraphStyle("title", fontName=BOLD, fontSize=24, leading=30, alignment=TA_CENTER, spaceAfter=10)
center = ParagraphStyle("center", parent=body, alignment=TA_CENTER)
code = ParagraphStyle("code", fontName="Courier", fontSize=9.5, leading=11.2, backColor=colors.HexColor("#f3f4f6"),
                      borderPadding=6, spaceAfter=10, spaceBefore=4)

def hl(t):
    """Highlight [[placeholders]] in yellow so the team can find them."""
    return re.sub(r"\[\[(.+?)\]\]", r'<span backColor="#fff176">[\1]</span>', t)

def P(t, s=body): return Paragraph(hl(t), s)
def B(items): return [Paragraph(hl(i), bullet, bulletText="•") for i in items]

class Doc(BaseDocTemplate):
    def __init__(self, fn):
        super().__init__(fn, pagesize=letter, leftMargin=inch, rightMargin=inch, topMargin=inch, bottomMargin=inch,
                         title="IP Geolocation and Network Mapper – Formal Project Documentation",
                         author="Group 3 – Yellow Submarine")
        fr = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="f")
        self.addPageTemplates([PageTemplate(id="cover", frames=[fr]),
                               PageTemplate(id="main", frames=[fr], onPage=self.footer)])
    def footer(self, c, d):
        c.setFont(FONT, 10); c.drawCentredString(letter[0]/2, 0.55*inch, f"IT26210 Alternative Assessment – Group 3 Yellow Submarine   |   Page {d.page-1}")
    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name in ("h1", "h2"):
            t = re.sub(r"<[^>]+>", "", f.getPlainText())
            key = f"h{self.seq.nextf('toc')}"
            self.canv.bookmarkPage(key)
            self.notify("TOCEntry", (0 if f.style.name == "h1" else 1, t, self.page - 1, key))

def tbl(data, widths, header=True, fs=None):
    rows = []
    for ri, r in enumerate(data):
        rows.append([Paragraph(hl(str(c)), cellb if (header and ri == 0) else cell) for c in r])
    t = Table(rows, colWidths=widths, repeatRows=1 if header else 0)
    st = [("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#6b7280")), ("VALIGN", (0,0), (-1,-1), "TOP"),
          ("LEFTPADDING", (0,0), (-1,-1), 4), ("RIGHTPADDING", (0,0), (-1,-1), 4)]
    if header: st.append(("BACKGROUND", (0,0), (-1,0), colors.HexColor("#dbeafe")))
    t.setStyle(TableStyle(st)); return t

def shot(label, h=1.7*inch):
    t = Table([[Paragraph(hl(f"[[INSERT SCREENSHOT: {label}]]"), ParagraphStyle("s", parent=cell, alignment=TA_CENTER))]],
              colWidths=[6.5*inch], rowHeights=[h])
    t.setStyle(TableStyle([("BOX", (0,0), (-1,-1), 1, colors.grey), ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
                           ("BACKGROUND", (0,0), (-1,-1), colors.HexColor("#f9fafb"))]))
    return t

S = []
# ---------------- Cover ----------------
S += [Spacer(1, 0.6*inch), P("University of Santo Tomas", center), P("College of Information and Computing Sciences", center),
      P("Bachelor of Science in Information Technology", center), Spacer(1, 0.7*inch),
      Paragraph("IP Geolocation and Network Mapper", title),
      P("A Python, REST API and CI/CD Capstone Application", ParagraphStyle("st", parent=center, fontName=ITAL, fontSize=14)),
      Spacer(1, 0.5*inch), P("<b>Formal Project Documentation</b>", center),
      P("IT26210 (DEVASC) – Alternative Assessment (Final Exam Equivalent)", center), Spacer(1, 0.5*inch),
      P("<b>Group 3 – “Yellow Submarine”</b>", center),
      P("Daniel Elauria De Dios<br/>Justin Carl Albelda<br/>Rohan Zarate", center),
      Spacer(1, 0.4*inch), P("Instructor: Ian Luna", center), P("December 2026", center),
      Spacer(1, 0.4*inch), P("Public GitHub repository: https://github.com/Magyo14/ip-address-app", center),
      NextPageTemplate("main"), PageBreak()]

# ---------------- TOC ----------------
S.append(Paragraph("Table of Contents", ParagraphStyle("tch", parent=h1)))
toc = TableOfContents(); toc.levelStyles = [
    ParagraphStyle("t0", fontName=BOLD, fontSize=12, leading=15, leftIndent=0, spaceBefore=3),
    ParagraphStyle("t1", fontName=FONT, fontSize=11, leading=13.5, leftIndent=18)]
S += [toc, PageBreak()]

# ---------------- 1 Objectives ----------------
S.append(Paragraph("1. Project Objectives", h1))
S.append(Paragraph("1.1 Background and Problem Statement", h2))
S += [P("Every device that reaches the Internet is identified by a public IP address, and network engineers, security analysts "
        "and support staff regularly need to answer the question “where in the world is this address, and who operates it?” "
        "Doing this by hand through a web browser is slow, not repeatable and impossible to integrate into automated workflows. "
        "As networks migrate from IPv4 to IPv6, the same task must also work for both address families [6], [7]."),
      P("This project, <i>IP Geolocation and Network Mapper</i>, automates that task. It is a Python application that "
        "retrieves a machine’s public IPv4 and IPv6 addresses, queries geolocation REST APIs over HTTPS, and displays the "
        "result in a colour, table-based dashboard together with a map link. The work simulates a real engineering project: "
        "it was planned and delivered as an Agile/Scrum team, versioned in GitHub, and verified by an automated Jenkins CI/CD "
        "pipeline on every commit, which are the core DevNet practices taught in IT26210 [3], [2].")]
S.append(Paragraph("1.2 General Objective", h2))
S.append(P("To design, develop and present a Python-based IP geolocation and network-mapping application that consumes REST APIs, "
           "is developed collaboratively using Agile/Scrum and GitHub, and is automatically built and tested through a Jenkins CI/CD pipeline."))
S.append(Paragraph("1.3 Specific Objectives", h2))
S += B(["<b>O1 – REST integration:</b> Retrieve the user’s public IPv4 and IPv6 addresses and geolocate any public address "
        "by consuming the ipify and ipapi.co REST APIs over HTTPS and parsing their JSON responses.",
        "<b>O2 – Robustness and validation:</b> Validate all user input and handle timeouts, HTTP errors, rate limiting, malformed "
        "JSON and missing IPv6 connectivity without crashing.",
        "<b>O3 – Dashboard:</b> Present city, region, country, coordinates, time zone, ISP/organisation and ASN for each address in a "
        "colour table dashboard, with a map link, JSON export and a standalone HTML dashboard.",
        "<b>O4 – Quality:</b> Verify the code with an automated Python unit-test suite (30 tests) that runs without network access.",
        "<b>O5 – Process and automation:</b> Deliver the work in Scrum sprints using GitHub version control and a Jenkins pipeline "
        "(checkout, dependency setup, lint, unit tests, smoke test, JUnit report) triggered by every push."])
S.append(Paragraph("1.4 Significance of the Project", h2))
S.append(P("For students, the project integrates the full DEVASC toolchain in one deliverable. For practitioners, the tool is a small, "
           "scriptable building block that can be embedded in monitoring, incident-response or inventory automation, where "
           "location and ownership context for an address speeds up triage."))

# ---------------- 2 Scope ----------------
S.append(Paragraph("2. Scope and Limitations", h1))
S.append(Paragraph("2.1 Scope", h2))
S.append(tbl([
    ["Area", "Included in the project"],
    ["Functionality", "Auto-detect public IPv4/IPv6; geolocate one or many user-supplied public IPs; IPv4 and IPv6 side-by-side comparison; JSON export; HTML dashboard export; OpenStreetMap pin link per address"],
    ["External APIs", "ipify (api.ipify.org, api6.ipify.org) for the caller’s public IP; ipapi.co (<font face='Courier'>/{ip}/json/</font>) for geolocation. Both consumed over HTTPS with timeouts"],
    ["User interface", "Command-line tool with a colour, table-based dashboard (Rich library); standalone, responsive HTML page"],
    ["Languages / libraries", "Python 3.10+, requests, rich, standard-library ipaddress/argparse/json/html"],
    ["Version control", "Public GitHub repository, feature-branch workflow, pull requests with peer review, README.md"],
    ["Quality / CI-CD", "pytest/unittest suite, flake8 linting, declarative Jenkinsfile that polls GitHub for new commits, GitHub Actions workflow on Python 3.10–3.12"],
    ["Process", "Agile/Scrum: product backlog, sprint planning, daily stand-ups, review and retrospective [15], [16]"],
], [1.4*inch, 5.1*inch]))
S.append(Spacer(1, 8))
S.append(Paragraph("2.2 Limitations", h2))
S += B(["<b>Accuracy.</b> IP geolocation is an estimate. Published studies show commercial databases agree well at country level but are "
        "far less reliable at city level, particularly for infrastructure addresses [22]. VPNs, proxies, CGNAT and mobile carriers can place an address far from the real user.",
        "<b>Third-party dependency and rate limits.</b> The free ipapi.co tier is rate limited, and ipify/ipapi.co availability is outside the team’s control. The tool reports such failures clearly but does not cache or retry.",
        "<b>Public addresses only.</b> Private (RFC 1918), loopback and link-local addresses are rejected because no external service can locate them.",
        "<b>IPv6 availability.</b> If the host has no IPv6 connectivity the tool shows a warning and continues with IPv4.",
        "<b>Interface.</b> Terminal dashboard and static HTML only; there is no live web server or interactive map tiles embedded in the application.",
        "<b>Network devices.</b> The project does not configure devices. NETCONF/YANG automation [23], [24] is reviewed in Section 3 as related work and proposed as future work."])

# ---------------- 3 Literature ----------------
S.append(Paragraph("3. Review of Related Literature", h1))
S.append(P("This review draws on 24 sources: standards (RFCs), academic papers, books, official API and tool documentation, and "
           "industry guidance. Sources are numbered in order of the reference list in Section 6."))
S.append(Paragraph("3.1 Network Programmability and Automation", h2))
S.append(P("Kreutz et al. describe how software-defined networking separates the control plane from the data plane and exposes "
           "networks through open, programmable interfaces [1]. Edelman, Lowe and Oswalt argue that the modern network engineer "
           "needs software skills (Python, APIs, data formats, version control and testing) because manual, device-by-device "
           "administration does not scale [2]. The Cisco Networking Academy DevNet Associate curriculum, on which this course is "
           "based, packages the same skills: Python, REST APIs, NETCONF/RESTCONF, Git and CI/CD [3]. NETCONF defines a protocol for "
           "installing, manipulating and deleting device configuration [23], and YANG provides the data-modelling language "
           "describing that configuration [24]. This project applies the REST/HTTPS and Python portions of that toolchain to a "
           "read-only, informational use case."))
S.append(Paragraph("3.2 REST, HTTP, JSON and Transport Security", h2))
S.append(P("Fielding’s doctoral dissertation introduced REST as an architectural style built on stateless client–server "
           "interaction, uniform interfaces and resource identifiers [4]. REST services are now almost always accessed using "
           "HTTP, whose semantics (methods, status codes, headers) are specified in RFC 9110 [5]. Responses are typically "
           "encoded as JSON, a lightweight text format standardised in RFC 8259 [8]. Transport Layer Security 1.3 [9] protects "
           "such traffic from eavesdropping and tampering; the OWASP API Security Top 10 additionally warns about unrestricted "
           "resource consumption, unsafe consumption of third-party APIs and security misconfiguration [21]. These "
           "principles directly shaped the design: only HTTPS endpoints are used, every call has a timeout, third-party JSON is "
           "treated as untrusted (type-coerced, defaulted and HTML-escaped on output), and errors are handled explicitly."))
S.append(Paragraph("3.3 IPv4 and IPv6 Addressing", h2))
S.append(P("IPv4, defined in RFC 791 [6], uses 32-bit addresses and is exhausted at the registry level. IPv6, specified in RFC 8200 [7], "
           "uses 128-bit addresses and is deployed alongside IPv4 (“dual stack”). A tool that handles only one family gives an "
           "incomplete picture of a host’s Internet presence, so this project detects and geolocates both. Python’s standard "
           "<font face='Courier'>ipaddress</font> module parses and classifies both families, including the <font face='Courier'>is_global</font> "
           "property used here to reject non-routable input [12]."))
S.append(Paragraph("3.4 IP Geolocation and Its Accuracy", h2))
S.append(P("IP geolocation maps an address to a physical location using registry data, routing information and measurement "
           "heuristics. Poese et al. compared widely used geolocation databases and found substantial disagreement and "
           "unreliability below country level, especially for router and infrastructure addresses [22]. The practical "
           "consequence, adopted in this project’s documentation and user interface, is that results should be presented as "
           "approximate and never as the precise position of a person or device."))
S.append(Paragraph("3.5 The APIs Selected", h2))
S.append(P("<b>ipify</b> is a minimal public API that returns the caller’s public IP as plain text or JSON; "
           "<font face='Courier'>api.ipify.org</font> serves IPv4 clients and <font face='Courier'>api6.ipify.org</font> is IPv6-capable, "
           "which allows both addresses of a dual-stack host to be discovered separately [11]. <b>ipapi.co</b> returns a "
           "JSON document containing fields such as city, region, country, postal code, latitude/longitude, time zone, "
           "organisation and ASN for a given IPv4 or IPv6 address, and signals failures with an error object [10]. The "
           "assignment also names ipstack as an acceptable provider; ipapi.co was chosen because the free tier works without "
           "registration, which simplifies automated testing and grading."))
S.append(Paragraph("3.6 Python Libraries", h2))
S.append(P("The <i>Requests</i> library provides a high-level HTTP client with timeouts and exception types [13]. <i>Rich</i> renders "
           "styled tables and panels in the terminal [14]. The standard-library <i>unittest</i> framework and the <i>pytest</i> runner "
           "support automated testing, with mocking used to isolate code from the network [12]."))
S.append(Paragraph("3.7 Agile and Scrum", h2))
S.append(P("The Agile Manifesto values working software, customer collaboration and responding to change over rigid plans [16]. "
           "Scrum, defined in the Scrum Guide, organises work into fixed-length sprints with a product backlog, sprint "
           "planning, a daily scrum, a sprint review and a retrospective, performed by a Product Owner, Scrum Master and developers [15]. "
           "Short feedback loops are especially valuable in a student team with limited time and differing schedules."))
S.append(Paragraph("3.8 Continuous Integration and Delivery; Jenkins", h2))
S.append(P("Fowler defines continuous integration as the practice of frequently merging work to a shared mainline, with each merge "
           "verified by an automated build and tests [17]. Humble and Farley extend this to continuous delivery, in which a "
           "deployment pipeline is the single path from commit to release [18]. Jenkins implements pipelines as code through a "
           "<i>Jenkinsfile</i>, in either declarative or scripted syntax, with stages, post-build actions and test-report publishing [19]. "
           "This project uses a declarative Jenkinsfile that polls GitHub for new commits."))
S.append(Paragraph("3.9 Git, GitHub and Social Coding", h2))
S.append(P("GitHub flow is a lightweight, branch-based workflow: create a branch from <font face='Courier'>main</font>, commit, open a "
           "pull request, discuss and review, then merge; webhooks can notify external systems such as Jenkins of each event [20]. "
           "Pull-request review spreads knowledge across the team and acts as a quality gate before code reaches the mainline."))
S.append(Paragraph("3.10 Synthesis and Gap Addressed", h2))
S.append(P("The literature shows that (a) network engineering is converging with software engineering [1], [2], (b) REST/JSON over "
           "secured HTTP is the dominant integration pattern [4], [5], [8], [9], (c) dual-stack awareness is now mandatory [6], [7], "
           "(d) geolocation data is useful but approximate [22], and (e) Agile and CI/CD are the accepted way to build such tools "
           "reliably [15], [17], [19]. Existing public websites answer the “where is this IP?” question for a human; this project "
           "contributes a small, tested, scriptable and pipeline-verified tool that treats IPv4 and IPv6 equally and fails safely."))

# ---------------- 4 Implementation ----------------
S.append(Paragraph("4. System Architecture and Implementation", h1))
S.append(Paragraph("4.1 Team Structure and Agile/Scrum Workflow", h2))
S.append(P("The team followed Scrum with three sprints of about ten days each between 14 November and 15 December 2026. Roles and individual "
           "technical contributions are summarised below and are expanded in the video demonstration."))
S.append(tbl([
    ["Member", "Scrum role", "Technical contribution"],
    ["Daniel Elauria De Dios", "Project Lead / Scrum Master", "CLI and launcher (cli.py, main.py), repository structure, README, sprint facilitation"],
    ["Justin Carl Albelda", "Lead Developer – API Integration", "REST client, IP validation and error handling (client.py)"],
    ["Rohan Zarate", "QA &amp; CI/CD Engineer / UI Developer", "Dashboard and exporters (dashboard.py, exporter.py), unit tests, Jenkins and GitHub Actions pipelines"],
], [1.7*inch, 1.7*inch, 3.1*inch]))
S.append(Spacer(1, 8))
S.append(P("<b>Scrum events.</b> Sprint planning at the start of each sprint; short stand-up check-ins in the team group chat; a sprint review demonstrating the working increment; and a retrospective recording what to start, stop and "
           "continue. <b>Artefacts.</b> The product backlog was kept as the user-story list below and tracked in the team group chat. "
           "<b>Definition of Done:</b> code reviewed by a teammate, flake8 clean, unit tests passing locally and in Jenkins, README updated."))
S.append(P("The table below shows the product backlog and its allocation to sprints."))
S.append(tbl([
    ["ID", "User story", "Sprint", "Status"],
    ["US-1", "As an engineer I can detect my public IPv4 and IPv6 addresses", "1", "Done"],
    ["US-2", "As an engineer I can geolocate any public IP and get normalised data", "1", "Done"],
    ["US-3", "As a user I get clear messages for invalid, private or unreachable input", "2", "Done"],
    ["US-4", "As a user I see results in a colour table dashboard with a map link", "2", "Done"],
    ["US-5", "As a user I can export JSON and a standalone HTML dashboard", "2", "Done"],
    ["US-6", "As a maintainer I have unit tests that run without the network", "2–3", "Done"],
    ["US-7", "As a maintainer every push is linted, tested and reported by Jenkins", "3", "Done"],
    ["US-8", "As a user I have a README with install and usage instructions", "3", "Done"],
], [0.6*inch, 4.2*inch, 0.8*inch, 0.9*inch]))
S.append(Spacer(1, 8))

S.append(Paragraph("4.2 System Architecture", h2))
S.append(P("The application is a layered command-line program. The CLI layer parses arguments and orchestrates the run. The "
           "REST-client layer is the only code that touches the network; it converts third-party JSON into an immutable "
           "<font face='Courier'>GeoResult</font> object. The presentation layer renders that object as a terminal table, JSON or HTML. "
           "Keeping these concerns separate allowed the team to work in parallel and to test each layer in isolation."))
S.append(Image("fig1_architecture.png", width=6.5*inch, height=6.5*inch*1240/2060 if False else 4.05*inch))
S.append(Spacer(1, 4))
S.append(tbl([
    ["Module", "Responsibility"],
    ["<font face='Courier'>ipgeo/client.py</font>", "Validates IPs; calls ipify and ipapi.co over HTTPS; maps errors to <font face='Courier'>GeoError</font>; returns <font face='Courier'>GeoResult</font>"],
    ["<font face='Courier'>ipgeo/dashboard.py</font>", "Builds the colour Rich table (one column per IP, IPv4 green, IPv6 magenta) and prints warnings"],
    ["<font face='Courier'>ipgeo/exporter.py</font>", "OpenStreetMap link generation, JSON export and a self-contained HTML dashboard with escaped output"],
    ["<font face='Courier'>ipgeo/cli.py</font>, <font face='Courier'>main.py</font>", "Argument parsing (IPs, --json, --html, --no-color, --version), orchestration and exit codes"],
    ["<font face='Courier'>tests/</font>", "30 unit tests with fake HTTP sessions"],
    ["<font face='Courier'>Jenkinsfile</font>, <font face='Courier'>.github/workflows/ci.yml</font>", "CI/CD pipelines"],
], [2.3*inch, 4.2*inch]))
S.append(Spacer(1, 8))
S.append(P("<b>Data flow.</b> (1) With no arguments, the CLI asks ipify for the public IPv4 and IPv6 addresses; with arguments it uses the supplied "
           "addresses. (2) Each address is validated with the <font face='Courier'>ipaddress</font> module. (3) A GET request to "
           "<font face='Courier'>https://ipapi.co/{ip}/json/</font> returns JSON. (4) The JSON is normalised: numbers are coerced to float, "
           "missing values become “N/A”. (5) The result is rendered and, if requested, exported. Failures at any step become "
           "warnings rather than exceptions that terminate the program."))
S.append(Paragraph("4.3 Implementation Details", h2))
S.append(P("<b>REST calls.</b> All requests share one helper that applies an 8-second timeout, a descriptive User-Agent and "
           "<font face='Courier'>raise_for_status()</font>, and converts network, HTTP and JSON-decoding failures into a single "
           "<font face='Courier'>GeoError</font>. The ipapi.co error payload (<font face='Courier'>{\"error\": true, \"reason\": ...}</font>) is "
           "also converted, so rate-limit responses produce a readable message. The geolocation call is shown below."))
S.append(Preformatted(
'''def lookup(ip: str, session: Any = requests) -> GeoResult:
    clean_ip = validate_ip(ip)                 # rejects private/invalid input
    data = _get_json(IPAPI_URL.format(ip=clean_ip), session)
    if data.get("error"):
        reason = data.get("reason") or data.get("message") or "unknown error"
        raise GeoError(f"ipapi.co returned an error for {clean_ip}: {reason}")
    return GeoResult(ip=_text(data.get("ip", clean_ip)),
                     version=ipaddress.ip_address(clean_ip).version,
                     city=_text(data.get("city")), ...
                     latitude=_to_float(data.get("latitude")), ...)''', code))
S.append(P("<b>IPv4 and IPv6.</b> <font face='Courier'>get_public_ip(version)</font> queries <font face='Courier'>api.ipify.org</font> for 4 and "
           "<font face='Courier'>api6.ipify.org</font> for 6, and verifies that the returned address really belongs to the requested family. "
           "Absence of an address (for example, a network without IPv6) returns <font face='Courier'>None</font> and produces a warning, "
           "because it is a normal network condition rather than a fault."))
S.append(P("<b>Dashboard.</b> <font face='Courier'>build_table()</font> creates one table column per address so IPv4 and IPv6 can be compared "
           "directly. Rows show version, city, region, country, postal code, coordinates, time zone with UTC offset, ISP/organisation, "
           "ASN and an OpenStreetMap link. The HTML exporter reproduces the same data as responsive cards and escapes every value with "
           "<font face='Courier'>html.escape</font> so that hostile API content cannot inject script."))
S.append(Image("fig3_dashboard.png", width=6.5*inch, height=3.77*inch))
S.append(P("Figure 3 – Terminal dashboard (live run for 8.8.8.8 and 2001:4860:4860::8888)", cap))
S.append(Image("fig4_html_report.png", width=6.5*inch, height=3.66*inch))
S.append(P("Figure 4 – Standalone HTML dashboard with map link", cap))

S.append(Paragraph("4.4 Version Control and Collaboration on GitHub", h2))
S.append(P("The repository is public and contains the source code, tests, pipeline definitions and a README with an overview, installation "
           "and usage instructions, testing instructions and CI/CD notes. The team used a branch-based GitHub flow [20]: "
           "<font face='Courier'>main</font> always holds working code; each backlog item is developed on a "
           "<font face='Courier'>feature/&lt;name&gt;</font> branch and merged through a pull request that needs one teammate’s review and a passing CI check. "
           "The repository is hosted at https://github.com/Magyo14/ip-address-app; every push to <font face='Courier'>main</font> triggers the GitHub Actions workflow and the local Jenkins pipeline, and every run so far has passed lint and all tests."))
S.append(Image("fig5_github_commits.png", width=6.5*inch, height=2.13*inch))
S.append(P("Figure 5 – GitHub collaboration evidence", cap))

S.append(Paragraph("4.5 Testing", h2))
S.append(P("Thirty automated tests verify behaviour without using the real network: a fake HTTP session returns canned responses or raises "
           "exceptions. The tests are written with <font face='Courier'>unittest</font> conventions and executed by pytest; flake8 enforces style."))
S.append(tbl([
    ["Area", "Representative tests", "Count"],
    ["IP validation", "valid IPv4/IPv6, canonical form, garbage, private/loopback/link-local rejected", "4"],
    ["Public-IP discovery", "IPv4 ok, IPv6 ok, IPv6 unavailable → None, wrong family → None, bad version", "5"],
    ["Geolocation lookup", "IPv4 and IPv6 parsing, API error payload, HTTP 429, invalid JSON, timeout, missing fields, private IP never hits network, HTTPS enforced", "8"],
    ["Dashboard / export", "column count, rendered content, empty results, OSM link, JSON round-trip, HTML escaping (XSS), file write", "8"],
    ["CLI", "auto-detect both families, IPv6 missing warning, invalid input, exit codes", "5"],
    ["<b>Total</b>", "", "<b>30</b> (all passing; flake8 clean)"],
], [1.5*inch, 4.1*inch, 0.9*inch]))
S.append(Spacer(1, 6))
S.append(Image("fig6_pytest.png", width=6.5*inch, height=2.15*inch))
S.append(P("Figure 6 – Local unit-test run", cap))

S.append(Paragraph("4.6 CI/CD Pipeline", h2))
S.append(P("The declarative <font face='Courier'>Jenkinsfile</font> is stored in the repository (pipeline as code [19]) and runs automatically because Jenkins "
           "polls GitHub every two minutes and builds each new commit, which implements the continuous-integration practice of verifying every integration [17]."))
S.append(Image("fig2_pipeline.png", width=6.5*inch, height=2.1*inch))
S.append(tbl([
    ["Stage", "Action", "Fails the build when"],
    ["Checkout", "<font face='Courier'>checkout scm</font>", "repository unreachable"],
    ["Setup Environment", "create virtualenv, install <font face='Courier'>requirements-dev.txt</font>", "dependency install fails"],
    ["Lint", "<font face='Courier'>flake8 ipgeo tests main.py</font>", "style or syntax errors"],
    ["Unit Tests", "<font face='Courier'>pytest --junitxml=reports/junit.xml</font>", "any test fails"],
    ["Smoke Test", "<font face='Courier'>python main.py --version</font>", "program cannot start"],
    ["Post", "<font face='Courier'>junit</font> publishes results; success / failure message", "n/a"],
], [1.5*inch, 3.2*inch, 1.8*inch]))
S.append(Spacer(1, 6))
S.append(P("A second workflow, <font face='Courier'>.github/workflows/ci.yml</font>, runs lint and tests on Python 3.10, 3.11 and 3.12 for "
           "every push and pull request, giving fast feedback on GitHub itself. Jenkins configuration used by the team: Jenkins 2.580.3 LTS on Java 21, "
           "running locally on a team member's Windows laptop (http://localhost:8080); a Pipeline job using "
           "<i>Pipeline script from SCM</i> that polls GitHub every two minutes, so no public webhook URL is needed."))
S.append(Image("fig7_jenkins.png", width=6.5*inch, height=4.58*inch))
S.append(P("Figure 7 – Jenkins pipeline execution", cap))

S.append(Paragraph("4.7 Security and Reliability Considerations", h2))
S += B(["HTTPS only; every request has a timeout; no credentials are stored (free tier, no API key in the repository; a future key would be read from an environment variable and listed in <font face='Courier'>.gitignore</font>).",
        "Input validation before any network call prevents needless external requests and accidental disclosure of internal addresses to third parties.",
        "Third-party data is treated as untrusted: types are coerced, missing values defaulted, HTML output escaped, and a test proves script tags are neutralised [21].",
        "Privacy: public IPs are sent to ipapi.co; users should be aware that the lookup is shared with that provider."])

S.append(Paragraph("4.8 Installation and Execution", h2))
S.append(Preformatted(
'''git clone https://github.com/Magyo14/ip-address-app.git
cd ip-address-app
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python main.py                                 # my IPv4 + IPv6
python main.py 8.8.8.8 2001:4860:4860::8888    # specific addresses
python main.py 1.1.1.1 --html output/report.html''', code))

# ---------------- 5 Conclusion ----------------
S.append(Paragraph("5. Conclusions and Recommendations", h1))
S.append(Paragraph("5.1 Conclusions", h2))
S.append(P("The project met all five specific objectives:"))
S.append(tbl([
    ["Objective", "Outcome"],
    ["O1 REST integration", "Public IPv4/IPv6 detection (ipify) and geolocation (ipapi.co) over HTTPS with JSON parsing implemented and demonstrated live."],
    ["O2 Robustness", "Validation and error handling for invalid/private input, timeouts, HTTP and API errors, bad JSON and missing IPv6; verified by tests."],
    ["O3 Dashboard", "Colour table dashboard, OpenStreetMap link, JSON and HTML exports implemented."],
    ["O4 Quality", "30 passing unit tests with mocked HTTP; flake8 clean."],
    ["O5 Process", "Scrum sprints, GitHub flow with PRs, and a Jenkins pipeline plus GitHub Actions workflow triggered on each push."],
], [1.7*inch, 4.8*inch]))
S.append(Spacer(1, 6))
S.append(P("Beyond the stated objectives, the team learned that separating the network layer from presentation makes automated testing "
           "straightforward, that a pipeline is most valuable when it fails fast on small errors, and that third-party APIs must be treated "
           "as an unreliable dependency. In practice, our test connection had no public IPv6 address, so automatic detection returned only IPv4; "
           "the tool reported this as a warning instead of failing, and IPv6 behaviour was verified by looking up a "
           "known public IPv6 address and by the mocked tests. A fresh Python installation lacked the "
           "<font face='Courier'>rich</font> library, which we solved by installing dependencies into a virtual "
           "environment from <font face='Courier'>requirements-dev.txt</font>. Git on Windows also treated the report "
           "PDF as a text file and would have altered its line endings, so we added a "
           "<font face='Courier'>.gitattributes</font> file that marks PDF and PNG files as binary."))
S.append(Paragraph("5.2 Recommendations and Future Work", h2))
S += B(["<b>Resilience:</b> add response caching, retry with exponential back-off, and a fallback provider (for example ipstack or an offline MaxMind GeoLite2 database) when ipapi.co is rate limited.",
        "<b>Accuracy:</b> query two providers and display agreement or a confidence indicator, reflecting the accuracy concerns in [22].",
        "<b>Interface:</b> a Flask or FastAPI web dashboard with an embedded interactive map (for example Folium/Leaflet).",
        "<b>Network mapping:</b> add traceroute hops and geolocate each hop to draw a path; integrate with NETCONF/RESTCONF to enrich device inventories [23], [24].",
        "<b>DevOps:</b> containerise with Docker, add a coverage threshold gate and a Jenkins notification stage that posts build results to Webex Teams.",
        "<b>Security:</b> manage an API key through Jenkins credentials and environment variables, and add dependency scanning."])

# ---------------- 6 References ----------------
S.append(Paragraph("6. References", h1))
refs = [
 "D. Kreutz, F. M. V. Ramos, P. E. Veríssimo, C. E. Rothenberg, S. Azodolmolky, and S. Uhlig, “Software-defined networking: A comprehensive survey,” <i>Proceedings of the IEEE</i>, vol. 103, no. 1, pp. 14–76, Jan. 2015.",
 "J. Edelman, S. S. Lowe, and M. Oswalt, <i>Network Programmability and Automation: Skills for the Next-Generation Network Engineer</i>. Sebastopol, CA, USA: O’Reilly Media, 2018.",
 "Cisco Networking Academy, “DevNet Associate (DEVASC) course,” Cisco Systems. [Online]. Available: https://www.netacad.com",
 "R. T. Fielding, “Architectural styles and the design of network-based software architectures,” Ph.D. dissertation, Dept. Inf. Comput. Sci., Univ. California, Irvine, CA, USA, 2000.",
 "R. Fielding, M. Nottingham, and J. Reschke, “HTTP Semantics,” IETF, RFC 9110, Jun. 2022. [Online]. Available: https://www.rfc-editor.org/rfc/rfc9110",
 "J. Postel, “Internet Protocol,” IETF, RFC 791, Sep. 1981. [Online]. Available: https://www.rfc-editor.org/rfc/rfc791",
 "S. Deering and R. Hinden, “Internet Protocol, Version 6 (IPv6) Specification,” IETF, RFC 8200, Jul. 2017. [Online]. Available: https://www.rfc-editor.org/rfc/rfc8200",
 "T. Bray, Ed., “The JavaScript Object Notation (JSON) Data Interchange Format,” IETF, RFC 8259, Dec. 2017. [Online]. Available: https://www.rfc-editor.org/rfc/rfc8259",
 "E. Rescorla, “The Transport Layer Security (TLS) Protocol Version 1.3,” IETF, RFC 8446, Aug. 2018. [Online]. Available: https://www.rfc-editor.org/rfc/rfc8446",
 "ipapi.co, “IP address location API documentation.” [Online]. Available: https://ipapi.co/api/",
 "ipify, “A simple public IP address API.” [Online]. Available: https://www.ipify.org/",
 "Python Software Foundation, “The Python Standard Library: ipaddress, unittest, argparse,” Python documentation. [Online]. Available: https://docs.python.org/3/library/",
 "K. Reitz et al., “Requests: HTTP for Humans,” documentation. [Online]. Available: https://requests.readthedocs.io",
 "W. McGugan, “Rich: Python library for rich text and beautiful formatting in the terminal,” documentation. [Online]. Available: https://rich.readthedocs.io",
 "K. Schwaber and J. Sutherland, “The Scrum Guide,” Nov. 2020. [Online]. Available: https://scrumguides.org",
 "K. Beck et al., “Manifesto for Agile Software Development,” 2001. [Online]. Available: https://agilemanifesto.org",
 "M. Fowler, “Continuous Integration,” May 2006. [Online]. Available: https://martinfowler.com/articles/continuousIntegration.html",
 "J. Humble and D. Farley, <i>Continuous Delivery: Reliable Software Releases through Build, Test, and Deployment Automation</i>. Boston, MA, USA: Addison-Wesley, 2010.",
 "Jenkins Project, “Pipeline,” Jenkins User Documentation. [Online]. Available: https://www.jenkins.io/doc/book/pipeline/",
 "GitHub, Inc., “GitHub flow,” GitHub Docs. [Online]. Available: https://docs.github.com/en/get-started/using-github/github-flow",
 "OWASP Foundation, “OWASP API Security Top 10 – 2023.” [Online]. Available: https://owasp.org/API-Security/",
 "I. Poese, S. Uhlig, M. A. Kaafar, B. Donnet, and B. Gueye, “IP geolocation databases: Unreliable?” <i>ACM SIGCOMM Computer Communication Review</i>, vol. 41, no. 2, pp. 53–56, Apr. 2011.",
 "R. Enns, M. Bjorklund, J. Schoenwaelder, and A. Bierman, Eds., “Network Configuration Protocol (NETCONF),” IETF, RFC 6241, Jun. 2011. [Online]. Available: https://www.rfc-editor.org/rfc/rfc6241",
 "M. Bjorklund, Ed., “The YANG 1.1 Data Modeling Language,” IETF, RFC 7950, Aug. 2016. [Online]. Available: https://www.rfc-editor.org/rfc/rfc7950",
]
for i, r in enumerate(refs, 1):
    S.append(Paragraph(f"[{i}] {r}", ref))

# ---------------- Appendix ----------------
S.append(PageBreak())
S.append(Paragraph("Appendix A – Deliverables Checklist", h1))
S.append(tbl([
    ["Requirement", "Where satisfied"],
    ["Public GitHub repository with README.md, linked in report and video description", "https://github.com/Magyo14/ip-address-app; README.md at repository root"],
    ["Python, REST APIs over HTTPS", "ipgeo/client.py; ipify + ipapi.co"],
    ["IPv4 and IPv6 retrieval and geolocation; location shown in UI dashboard", "Sections 4.2–4.3; Figures 3–4"],
    ["Agile/Scrum team workflow", "Section 4.1"],
    ["GitHub version control", "Section 4.4; Figure 5"],
    ["Automated testing", "Section 4.5; tests/ (30 tests)"],
    ["Jenkins CI/CD pipeline", "Section 4.6; Jenkinsfile; Figure 7"],
    ["15+ literature sources", "Section 3 and 6 (24 sources)"],
    ["5–10 minute video with every member and live demo", "https://drive.google.com/file/d/1KkfC4hIjyPEfQysugbO99gyL9AumW9MZ/view?usp=sharing"],
], [3.6*inch, 2.9*inch]))

doc = Doc("IP_Geolocation_Network_Mapper_Report.pdf")
doc.multiBuild(S)
print("built")
