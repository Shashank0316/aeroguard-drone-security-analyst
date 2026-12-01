"""Generate the AEROGUARD technical report PDF from project-verified results."""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "AEROGUARD_Technical_Report.pdf"
STATIC_OUT = ROOT / "static" / "AEROGUARD_Technical_Report.pdf"
PUBLIC_APP_URL = "https://aeroguard-drone-security-analyst.streamlit.app"
PUBLIC_REPORT_URL = f"{PUBLIC_APP_URL}/app/static/AEROGUARD_Technical_Report.pdf"

INK = colors.HexColor("#192231")
MUTED = colors.HexColor("#627086")
NAVY = colors.HexColor("#17243A")
LILAC = colors.HexColor("#766FC6")
PALE = colors.HexColor("#F1F3FA")
PALE_BLUE = colors.HexColor("#EAF0F8")
PALE_GREEN = colors.HexColor("#E9F5EF")
PALE_AMBER = colors.HexColor("#FBF2E4")
GRID = colors.HexColor("#D9DFEA")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="CoverTitleX", parent=styles["Title"], fontName="Helvetica-Bold",
    fontSize=31, leading=36, textColor=NAVY, alignment=TA_LEFT, spaceAfter=5,
))
styles.add(ParagraphStyle(
    name="CoverSubX", parent=styles["Normal"], fontName="Helvetica",
    fontSize=13, leading=18, textColor=MUTED, spaceAfter=12,
))
styles.add(ParagraphStyle(
    name="H1X", parent=styles["Heading1"], fontName="Helvetica-Bold",
    fontSize=17, leading=21, textColor=NAVY, spaceBefore=4, spaceAfter=8,
))
styles.add(ParagraphStyle(
    name="H2X", parent=styles["Heading2"], fontName="Helvetica-Bold",
    fontSize=10.5, leading=13, textColor=LILAC, spaceBefore=7, spaceAfter=4,
))
styles.add(ParagraphStyle(
    name="BodyX", parent=styles["BodyText"], fontName="Helvetica",
    fontSize=8.6, leading=12.2, textColor=INK, spaceAfter=5,
))
styles.add(ParagraphStyle(
    name="SmallX", parent=styles["BodyText"], fontName="Helvetica",
    fontSize=7.2, leading=9.4, textColor=MUTED, spaceAfter=3,
))
styles.add(ParagraphStyle(
    name="CellX", parent=styles["BodyText"], fontName="Helvetica",
    fontSize=7.3, leading=9.1, textColor=INK,
))
styles.add(ParagraphStyle(
    name="CellHeadX", parent=styles["BodyText"], fontName="Helvetica-Bold",
    fontSize=7.3, leading=9.1, textColor=colors.white,
))
styles.add(ParagraphStyle(
    name="CalloutX", parent=styles["BodyText"], fontName="Helvetica-Bold",
    fontSize=9, leading=12, textColor=NAVY, leftIndent=4, rightIndent=4,
    spaceAfter=2,
))
styles.add(ParagraphStyle(
    name="CodeX", parent=styles["Code"], fontName="Courier",
    fontSize=7, leading=9, textColor=INK, backColor=PALE,
    borderPadding=5, spaceAfter=4,
))
styles.add(ParagraphStyle(
    name="CenterSmallX", parent=styles["SmallX"], alignment=TA_CENTER,
))


def P(text: str, style: str = "BodyX") -> Paragraph:
    return Paragraph(text, styles[style])


def bullet(text: str) -> Paragraph:
    return Paragraph(f"&#8226;&nbsp; {text}", styles["BodyX"])


def make_table(rows, widths, header=True):
    formatted = []
    for i, row in enumerate(rows):
        cell_style = styles["CellHeadX"] if header and i == 0 else styles["CellX"]
        formatted.append([Paragraph(str(value), cell_style) for value in row])
    table = Table(formatted, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.35, GRID),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    if header:
        commands.append(("BACKGROUND", (0, 0), (-1, 0), NAVY))
        if len(rows) > 1:
            commands.append(("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]))
    table.setStyle(TableStyle(commands))
    return table


def footer(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setFillColor(colors.HexColor("#F8F9FC"))
    canvas.rect(0, height - 8 * mm, width, 8 * mm, stroke=0, fill=1)
    canvas.setFillColor(LILAC)
    canvas.rect(0, height - 8 * mm, 4 * mm, 8 * mm, stroke=0, fill=1)
    canvas.setStrokeColor(GRID)
    canvas.setLineWidth(0.5)
    canvas.line(18 * mm, 15 * mm, width - 18 * mm, 15 * mm)
    canvas.setFont("Helvetica", 7.2)
    canvas.setFillColor(MUTED)
    canvas.drawString(18 * mm, 10 * mm, "AEROGUARD | AI Engineer Prototype Report")
    canvas.drawRightString(width - 18 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


doc = SimpleDocTemplate(
    str(OUT), pagesize=A4,
    rightMargin=18 * mm, leftMargin=18 * mm,
    topMargin=17 * mm, bottomMargin=21 * mm,
    title="AEROGUARD - Technical Approach and Prototype Report",
    author="AEROGUARD Candidate Submission",
    subject="Drone Security Analyst Agent prototype",
)
story = []

# PAGE 1 - cover and executive results
story += [
    Spacer(1, 12 * mm),
    P("AEROGUARD", "CoverTitleX"),
    P("Intelligent Drone Security Analyst", "CoverSubX"),
    HRFlowable(width="100%", thickness=1.2, color=LILAC, spaceBefore=2, spaceAfter=12),
    P("Technical Approach and Prototype Report", "H1X"),
    P("A local-first prototype for a docked drone monitoring a fixed property. It converts timestamped frame observations and telemetry into searchable events, explainable safety/security alerts, temporal context and evidence-grounded analyst answers.", "BodyX"),
    Spacer(1, 3 * mm),
    P("Validated sample outcomes", "H2X"),
]
summary = [
    ["Measure", "Observed result"],
    ["Frames processed", "12 simulated frame records spanning December 1-2, 2026"],
    ["Events indexed", "12 object/activity event records stored in SQLite"],
    ["Rule alerts", "6 alerts across after-hours, possible loitering, repeat-vehicle and telemetry rules"],
    ["Vehicle observations", "5 observations across 5 frames: blue Ford F150 (3), white van (1), red sedan (1)"],
    ["Search", "Retrieval by object/description, zone, type and date; SQLite FTS5 when available"],
    ["Context and Q&A", "Bounded recent context, persisted snapshots, one-sentence summary and follow-up answers"],
    ["Visual evidence UI", "12 synthetic display-only stills mapped to frame IDs; not camera footage or VLM output"],
    ["Automated QA", "21 pytest tests passed"],
]
story += [make_table(summary, [43 * mm, 131 * mm]), Spacer(1, 7 * mm)]
callout = Table([[P("Evidence-first design: the system keeps observed frame records, appearance-based grouping and rule interpretation separate. Similar appearance is not identity verification. Alerts are decision-support signals and require human review.", "CalloutX")]], colWidths=[174 * mm])
callout.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), PALE_GREEN),
    ("BOX", (0, 0), (-1, -1), 0.55, colors.HexColor("#B8D9C8")),
    ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
    ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
]))
story += [callout, Spacer(1, 6 * mm),
          P("Assignment alignment", "H2X"),
          P("The prototype covers simulated drone telemetry and frame processing, object/activity event logging, rule-triggered security/safety alerts, timestamped frame-by-frame indexing, a feature specification, architecture artifacts, QA documentation, a setup README, AI-assisted workflow notes and a PDF report. The bonus one-sentence summary and follow-up Q&A capabilities are included.", "BodyX"),
          P("Confidentiality: keep the GitHub repository private and do not redistribute the original assignment PDF or its personalized submission link.", "SmallX"),
          PageBreak()]

# PAGE 2 - feature specification and architecture
story += [P("1. Feature Specification", "H1X"),
          P("Value proposition", "H2X"),
          P("AEROGUARD helps property owners review a docked drone's daily surveillance coverage by converting timestamped video-frame observations and telemetry into searchable records, explainable alerts and a concise activity summary. The goal is to reduce manual review effort and help an operator locate evidence relevant to an incident or safety condition.", "BodyX"),
          P("Three key requirements", "H2X"),
          bullet("Frame understanding and indexing: preserve frame ID, time, zone, telemetry, narrative and typed object/activity detections; support object, zone and time queries."),
          bullet("Explainable event and alert generation: evaluate configurable after-hours, loitering, repeated-appearance and telemetry rules; attach severity, reason, recommendation and evidence frame IDs."),
          bullet("Contextual security analysis: maintain bounded recent context, persist snapshots, summarize the session and answer follow-up questions from indexed history."),
          P("2. System Architecture", "H1X")]
architecture_path = ROOT / "docs" / "architecture.png"
if architecture_path.exists():
    arch = Image(str(architecture_path), width=170 * mm, height=95 * mm)
    arch.hAlign = "CENTER"
    story += [arch]
else:
    story += [P("See docs/architecture.mmd for the Mermaid system flow.", "BodyX")]
story += [P("The ingestion pipeline normalizes both deterministic text parsing and optional actual-image VLM analysis into one typed event contract. SQLite is the source of truth for frame/event history. The rule engine produces explainable alerts, while the context manager and analyst support temporal questions. The Streamlit dashboard is the review surface.", "BodyX"),
          P("Core components", "H2X")]
components = [
    ["Component", "Responsibility"],
    ["Input and telemetry", "Frame/session IDs, timestamp, zone, GPS-like coordinates, altitude, speed and drone state."],
    ["Analysis adapters", "Deterministic description parser for the required simulation; optional image-to-JSON VLM adapter for genuine images."],
    ["SQLite index", "Frame, event, alert and context tables; B-tree indexes and FTS5 search where available."],
    ["Rule engine", "After-hours presence, stationary loitering, repeated appearance and telemetry threshold."],
    ["Context and analyst", "Bounded recent observations, persisted snapshots, evidence search and follow-up Q&A."],
    ["Dashboard", "Metrics, visual frame gallery, alert review, object/zone charts, filters, frame preview and report download."],
]
story += [make_table(components, [40 * mm, 134 * mm]), PageBreak()]

# PAGE 3 - implementation and sample scenarios
story += [P("3. Implementation and Cross-Domain Indexing", "H1X"),
          P("Frame/event data model", "H2X"),
          P("Each source frame has a stable frame ID, session ID, sequence, timestamp, zone, telemetry and description. Parsed detections are stored as event records with entity type, label, appearance-group key, attributes, activity, confidence and source frame ID. The SQLite store has timestamp/zone/session/entity indexes and an FTS5 text index when supported. A LIKE fallback preserves search behavior where FTS5 is unavailable.", "BodyX"),
          P("Context management", "H2X"),
          P("The rolling working context is bounded to 40 observations by default. A context snapshot is persisted after processing, but summaries and follow-up answers are rebuilt from durable SQLite history. This keeps prompt/context growth bounded while retaining a queryable record of earlier frames and alerts.", "BodyX"),
          P("Rule-based alert logic", "H2X")]
rules = [
    ["Rule", "Default condition", "Severity"],
    ["After-hours person", "Person-like observation in a restricted zone, 22:00-05:00", "High"],
    ["Possible loitering", "Stationary observations for one appearance group and zone span >=10 minutes", "High"],
    ["Repeated vehicle appearance", "Appearance-group key appears >=2 times within 24 hours", "Medium"],
    ["Telemetry threshold", "Reported altitude exceeds configurable prototype threshold of 120 m", "Medium"],
]
story += [make_table(rules, [38 * mm, 111 * mm, 25 * mm]), Spacer(1, 4 * mm),
          P("The 120 m threshold is a demonstration configuration, not a regulatory or flight-safety limit. Similarity groups may produce false associations and do not confirm physical identity. Every alert should be verified by an operator.", "SmallX"),
          P("Example outputs", "H2X")]
outputs = [
    ["Query / scenario", "Observed sample result"],
    ["Blue truck at garage", "Frames ag-demo-001, ag-demo-002 and ag-demo-003 record the blue Ford F150 at the main gate/garage."],
    ["Vehicle follow-up", "5 vehicle observations in 5 frames: blue Ford F150 (3), white van (1), red sedan (1)."],
    ["Midnight loitering", "Possible loitering alert at 00:12 on Dec 2, 2026; evidence frames 006-008; approximate dwell 14 minutes."],
    ["Altitude anomaly", "Sample warehouse frame at 01:10 reports 132 m, exceeding the configurable 120 m prototype threshold."],
]
story += [make_table(outputs, [42 * mm, 132 * mm]), Spacer(1, 4 * mm),
          P("Bonus capabilities", "H2X"),
          P("The ContextManager generates a one-sentence session/video summary from indexed events. SecurityAnalyst supports follow-up questions about vehicle/person/animal observations, alert history, zones and the overall session. Compound questions are answered in separate sections so a vehicle question and an alert question are both addressed.", "BodyX"),
          PageBreak()]

# PAGE 4 - model choices, AI-assisted work, assumptions
story += [P("4. Model, Agent and AI-Assisted Workflow", "H1X"),
          P("Vision-language model choice", "H2X"),
          P("The optional image adapter uses an OpenAI-compatible vision endpoint and defaults to a Qwen2.5-VL model identifier. A generative VLM is a suitable design choice because the downstream pipeline needs both a natural-language frame description and structured detections. CLIP is useful for image/text similarity or candidate ranking but does not independently produce the required event narrative. A BLIP-style captioner can describe an image, but a separate extraction/normalization step is still needed for typed object/activity fields. No comparative model benchmark was run.", "BodyX"),
          P("LangChain agent design", "H2X"),
          P("The optional LangChain tool-calling agent exposes bounded retrieval tools: frame search, entity history, alert listing and session summary. The LLM is positioned as an analyst interface over indexed evidence, not as the source of alert decisions. When the endpoint is missing, deterministic retrieval remains available. In the hosted Streamlit demo, the deterministic mode is used unless a separately reachable model endpoint is configured.", "BodyX"),
          P("AI tools and workflow impact", "H2X"),
          P("OpenAI ChatGPT assisted with assignment decomposition, feature and architecture planning, schema/module scaffolding, rule and QA scenario drafting, compound-question review, UI polish and documentation. Image generation created the 12 synthetic gallery stills for presentation only. The candidate reviewed the structure and kept important boundaries explicit: simulated parsing is not VLM inference; display stills are not model inputs; alert rules remain deterministic; context is bounded; and appearance-group language is not identity confirmation.", "BodyX"),
          P("A useful iteration occurred when the compound analyst question initially prioritized alert keywords and omitted vehicle counts. The analyst was changed to build independent response sections and a regression test was added. The loitering rule was also narrowed to stationary observations in one zone to avoid treating a passing pedestrian as a loitering case.", "BodyX"),
          P("Assumptions and limits", "H2X")]
assumptions = [
    ["Area", "Prototype assumption"],
    ["Input", "Text descriptions simulate frame content; telemetry arrives as timestamped structured fields."],
    ["Time", "Sample timestamps are timezone-aware Asia/Kolkata (+05:30)."],
    ["Zones", "Main Gate, Garage, Loading Bay, Warehouse, Perimeter and Yard are illustrative."],
    ["Identity", "Appearance grouping is heuristic; it is not person/vehicle identity verification."],
    ["Thresholds", "10-minute stationary loitering, 24-hour repeat-appearance window and 120 m demo altitude threshold."],
    ["Operations", "No live drone control, RTSP ingestion, dispatch, face recognition or license-plate OCR."],
]
story += [make_table(assumptions, [34 * mm, 140 * mm]), Spacer(1, 3 * mm),
          P("The optional VLM and LangChain integrations are included in source but actual external inference was not run in the deterministic hosted validation. The mocked VLM adapter test validates the typed interface only; it is not a live model quality result.", "SmallX"),
          PageBreak()]

# PAGE 5 - QA and benchmark
story += [P("5. Quality Assurance and Scalability", "H1X"),
          P("Automated tests", "H2X"),
          P("The final release passed 21 pytest tests covering parser behavior, VLM adapter contract, frame ingestion, SQLite persistence/search, zone/time filters, after-hours alerts, repeated vehicle appearance, midnight-spanning loitering, telemetry thresholds, bounded context, summary generation, analyst follow-ups, compound questions, separation of synthetic display assets from VLM inputs and absolute public PDF URL construction.", "BodyX"),
          P("Validation results", "H2X")]
qa = [
    ["Validation", "Observed result"],
    ["pytest", "21 passed"],
    ["Python compile check", "dashboard.py, package modules and scripts compile successfully"],
    ["CLI demo", "12 frames processed, 12 event rows and 6 new alerts"],
    ["SQLite frame search", "Ford F150 query returns the three relevant sample frame rows"],
    ["Analyst Q&A", "5 vehicle observations plus alert evidence in compound vehicle/alert question"],
    ["Visual evidence", "12 local display images mapped to frame IDs and kept separate from VLM input"],
]
story += [make_table(qa, [42 * mm, 132 * mm]), Spacer(1, 4 * mm),
          P("Deterministic scalability smoke test", "H2X")]
bench = [
    ["Frames", "Ingestion (frames/s)", "Search results", "Search (ms)", "Summary (ms)"],
    ["100", "247.0", "100", "2.29", "1.02"],
    ["500", "235.6", "500", "64.36", "1.68"],
    ["1,000", "230.0", "1,000", "52.81", "1.64"],
]
story += [make_table(bench, [24 * mm, 39 * mm, 31 * mm, 35 * mm, 35 * mm]), Spacer(1, 4 * mm),
          P("These are single-run development-container timings from deterministic synthetic data. They exclude VLM inference, image decoding, network/telemetry ingestion and concurrent users. They demonstrate a repeatable scale-check path and not a production capacity guarantee.", "SmallX"),
          P("What was not validated", "H2X"),
          bullet("Real-world VLM precision/recall, hallucination rate or image-model latency on labelled property footage."),
          bullet("Live drone/RTSP transport, GPS clock synchronization, packet loss recovery or flight safety."),
          bullet("Operational false-alarm rate or appropriateness of the sample thresholds for a real site."),
          bullet("Production data retention, encryption, RBAC, audit trail and privacy requirements."),
          PageBreak()]

# PAGE 6 - visual evidence appendix
story += [P("Appendix A. Visual Evidence Gallery", "H1X"),
          P("The following contact sheet previews the 12 synthetic CCTV-style stills bundled with the Streamlit dashboard. Each tile maps to one sample frame ID, ag-demo-001 through ag-demo-012. The stills are display-only assets chosen to make the simulated scenario visually reviewable. Underlying detections are produced by the sample text descriptions and telemetry; the images are not camera captures and are not passed to the VLM.", "BodyX")]
contact_path = ROOT / "docs" / "demo_frame_contact_sheet.jpg"
if contact_path.exists():
    contact = Image(str(contact_path), width=174 * mm, height=174 * mm)
    contact.hAlign = "CENTER"
    story += [contact]
story += [P("For actual image analysis, select permitted real footage and use the OpenCV sampling script with a configured VLM endpoint. Keep model-generated frame descriptions and provenance separate from this synthetic sample gallery.", "SmallX"),
          PageBreak()]

# PAGE 7 - UI, deployment, handoff and next steps
story += [P("6. Dashboard Design and Deployment", "H1X"),
          P("User-interface design", "H2X"),
          P("The final dashboard uses a dark navy theme with lilac/cyan accents, rounded surfaces, layered backgrounds and softened borders. Extra top safe-area spacing keeps the first panel clear of Streamlit Community Cloud's floating toolbar; border-box sizing and width constraints reduce clipped edges. Hover states give pointer feedback, and modern browsers progressively fade major sections into view as the user scrolls; reduced-motion preferences disable these effects. The PDF opens through an absolute st.link_button URL to avoid a relative path inheriting the internal /~/+/ route. Native Streamlit widgets remain responsible for search, filters, charts, tables, context inspection and report download.", "BodyX"),
          P("Deployment sequence", "H2X"),
          bullet("Push the project contents to the private GitHub repository; keep credentials, local databases and the confidential source assignment PDF out of Git."),
          bullet("Invite assignments@flytbase.com as a GitHub collaborator and confirm access."),
          bullet("Connect GitHub to Streamlit Community Cloud, create an app from the private repository, choose branch main and entrypoint dashboard.py, select Python 3.11 and deploy."),
          bullet("Validate the build, run/reset the 12-frame sample, test search and follow-up questions, and verify the report-download control."),
          bullet("Keep GitHub private. If the submission portal requires anyone-with-the-link access, set the Streamlit app sharing setting to public independently of repository visibility and verify in an incognito browser."),
          P("The detailed ordered steps and official Streamlit links are in DEPLOY_STREAMLIT_CLOUD.md. The deployed app URL, not localhost, belongs in the Deployed Assignment Link field.", "BodyX"),
          P("Documentation and submission links", "H2X"),
          P("The project README, feature specification, architecture diagram/source, QA plan, AI-assisted development notes and this PDF are included in the repository. The PDF is mirrored under static/ and Streamlit static serving is enabled. The dashboard exposes the public PDF using an absolute link_button URL (not a relative Markdown URL), preventing Streamlit Community Cloud's internal /~/+/ route from being accidentally prefixed. The configured Documentation Link is " + PUBLIC_REPORT_URL + ". Open it in an incognito browser after deployment and verify that the PDF loads before entering it in the portal. If the app subdomain changes, update AEROGUARD_PUBLIC_APP_URL and regenerate the report.", "BodyX"),
          P("Demo video / voiceover reference", "H2X"),
          P("Recording URL(s): to be added after the candidate records the required screen recording(s) with their own voiceover. The recording should show frame processing, frame descriptions and gallery, context summary, analyst recommendations, indexed search, alert evidence, the scalability test and innovative features. Grant the evaluator view access and reference the actual video URL(s) in the report/email before submission.", "BodyX"),
          P("Limitations and future work", "H2X"),
          bullet("Run a validated VLM and detector/tracker ensemble on a labelled site dataset; measure precision, recall, false alarms, latency and inference cost."),
          bullet("Add real telemetry transport, camera clock synchronization, object-track lifecycle management and duplicate-event handling."),
          bullet("Add semantic retrieval only if exact/FTS retrieval becomes insufficient; add encryption, RBAC, audit logs, privacy governance and data retention before production."),
          P("Conclusion", "H2X"),
          P("AEROGUARD demonstrates a reproducible path from timestamped observations and telemetry to searchable frame evidence, deterministic alerts, temporal context and analyst follow-up questions. Its main engineering principle is to keep evidence and alert decisions explicit while using VLM and LangChain components as optional intelligence layers. The prototype is suitable for evaluation and is not a production security or flight-safety system.", "BodyX"),
          Spacer(1, 2 * mm),
          P("Official Streamlit guidance: docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy and docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app.", "SmallX")]

OUT.parent.mkdir(parents=True, exist_ok=True)
STATIC_OUT.parent.mkdir(parents=True, exist_ok=True)
doc.build(story, onFirstPage=footer, onLaterPages=footer)
# Keep the report download and publicly served static PDF byte-for-byte identical.
STATIC_OUT.write_bytes(OUT.read_bytes())
print(OUT)
print(STATIC_OUT)
