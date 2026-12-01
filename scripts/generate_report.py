from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
    Image, KeepTogether, HRFlowable
)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "AEROGUARD_Technical_Report.pdf"

NAVY = colors.HexColor("#1F3556")
BLUE = colors.HexColor("#2C5B8A")
PALE = colors.HexColor("#EEF3F8")
INK = colors.HexColor("#202A35")
MUTED = colors.HexColor("#5E6B78")
GREEN = colors.HexColor("#EAF5EF")
AMBER = colors.HexColor("#FFF4E4")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=27, leading=32, textColor=NAVY, alignment=TA_LEFT, spaceAfter=8))
styles.add(ParagraphStyle(name="SubTitle", parent=styles["Normal"], fontName="Helvetica", fontSize=12, leading=17, textColor=MUTED, spaceAfter=10))
styles.add(ParagraphStyle(name="H1x", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=17, leading=21, textColor=NAVY, spaceBefore=5, spaceAfter=9))
styles.add(ParagraphStyle(name="H2x", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=11, leading=14, textColor=BLUE, spaceBefore=8, spaceAfter=5))
styles.add(ParagraphStyle(name="Bodyx", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.2, leading=13.3, textColor=INK, spaceAfter=6))
styles.add(ParagraphStyle(name="Smallx", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.7, leading=10.5, textColor=MUTED, spaceAfter=3))
styles.add(ParagraphStyle(name="Callout", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=10, leading=14, textColor=NAVY, leftIndent=6, rightIndent=6, spaceAfter=3))
styles.add(ParagraphStyle(name="Cell", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.7, leading=10, textColor=INK))
styles.add(ParagraphStyle(name="CellHead", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=7.7, leading=10, textColor=colors.white))
styles.add(ParagraphStyle(name="Mono", parent=styles["Code"], fontName="Courier", fontSize=7.4, leading=10, textColor=INK, backColor=PALE, borderPadding=5, spaceAfter=6))


def P(text, style="Bodyx"):
    return Paragraph(text, styles[style])


def bullet(text):
    return Paragraph(f"&#8226;&nbsp; {text}", styles["Bodyx"])


def make_table(data, widths, header=True):
    converted = []
    for ridx, row in enumerate(data):
        converted.append([Paragraph(str(c), styles["CellHead"] if header and ridx == 0 else styles["Cell"]) for c in row])
    table = Table(converted, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    command = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D6DEE7")),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    if header:
        command += [("BACKGROUND", (0, 0), (-1, 0), NAVY)]
        if len(data) > 1:
            command += [("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE])]
    table.setStyle(TableStyle(command))
    return table


def footer(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setStrokeColor(colors.HexColor("#D8E0E8"))
    canvas.setLineWidth(0.5)
    canvas.line(18 * mm, 15 * mm, w - 18 * mm, 15 * mm)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(18 * mm, 10 * mm, "AEROGUARD | FlytBase AI Engineer Assignment")
    canvas.drawRightString(w - 18 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


doc = SimpleDocTemplate(
    str(OUT), pagesize=A4,
    rightMargin=18 * mm, leftMargin=18 * mm,
    topMargin=17 * mm, bottomMargin=21 * mm,
    title="AEROGUARD Technical Report", author="Candidate"
)
story = []

# PAGE 1
story += [Spacer(1, 14 * mm), P("AEROGUARD", "CoverTitle"), P("Intelligent Drone Security Analyst", "SubTitle"),
          HRFlowable(width="100%", thickness=1.2, color=BLUE, spaceBefore=4, spaceAfter=14),
          P("Technical Approach and Prototype Report", "H1x"),
          P("A local-first prototype for a docked drone monitoring a fixed property. It converts timestamped frame observations and telemetry into searchable events, explainable security alerts, temporal context and follow-up analyst answers.", "Bodyx"),
          Spacer(1, 4 * mm)]
summary = [
    ["Prototype result", "Validated outcome"],
    ["Frame ingestion", "12 simulated frames processed across December 1-2, 2026"],
    ["Indexed events", "12 object/activity event rows stored in SQLite"],
    ["Rule alerts", "6 alerts across repeat-vehicle, after-hours, loitering and telemetry rules"],
    ["Search", "Frame retrieval by words, object, zone and timestamp"],
    ["Follow-up Q&amp;A", "Vehicle observations, alerts and session summaries are queryable"],
    ["Visual frame gallery", "12 synthetic illustrative stills mapped to sample frame IDs; not real drone footage"],
    ["Automated QA", "14 pytest tests passed"],
]
story += [make_table(summary, [42 * mm, 132 * mm]), Spacer(1, 8 * mm)]
call = Table([[P("Design principle: the system separates observed evidence, heuristic grouping and rule-based interpretation. Similar appearance is not treated as confirmed identity, and alerts require human verification.", "Callout")]], colWidths=[174 * mm])
call.setStyle(TableStyle([("BACKGROUND", (0,0),(-1,-1), GREEN), ("BOX", (0,0),(-1,-1), 0.6, colors.HexColor("#B7D8C4")), ("LEFTPADDING",(0,0),(-1,-1),9), ("RIGHTPADDING",(0,0),(-1,-1),9), ("TOPPADDING",(0,0),(-1,-1),8), ("BOTTOMPADDING",(0,0),(-1,-1),8)]))
story += [call, Spacer(1, 8 * mm), P("Assignment alignment", "H2x"),
          P("The prototype addresses simulated telemetry and frame processing, object/activity event logging, rule-triggered security/safety alerts, frame-by-frame database indexing, QA scenarios, design artifacts, setup instructions and AI-assisted development notes. The two requested bonus capabilities are also included: a one-sentence session summary and follow-up Q&amp;A.", "Bodyx"),
          P("Confidentiality: this report and source repository are intended for the private candidate evaluation. Keep the repository private and do not publish the assignment document.", "Smallx"), PageBreak()]

# PAGE 2
story += [P("1. Feature Specification", "H1x"),
          P("Value proposition", "H2x"),
          P("AEROGUARD helps a property owner review a drone's daily surveillance coverage by turning timestamped observations and telemetry into searchable records, explainable alerts and a concise activity summary. It reduces manual review effort and helps an operator locate the frames relevant to a security or safety event.", "Bodyx"),
          P("Key requirements", "H2x"),
          bullet("Index each frame with timestamp, source ID, zone, telemetry, description, typed detections, attributes and confidence."),
          bullet("Evaluate configurable rules and create alerts with severity, reason, recommendation and supporting frame IDs."),
          bullet("Maintain bounded recent context, persist session snapshots and answer follow-up questions from indexed history."),
          P("2. Architecture", "H1x")]
architecture_path = ROOT / "docs" / "architecture.png"
img = Image(str(architecture_path), width=172 * mm, height=95 * mm)
img.hAlign = "CENTER"
story += [img, P("The processing path is deliberately modular. The deterministic parser supports the assignment's simulated descriptions. An optional VLM path handles actual image frames. Both produce the same typed detection contract before persistence and rule evaluation.", "Smallx"),
          P("Core components", "H2x")]
comp = [
    ["Component", "Responsibility"],
    ["Ingestion + telemetry", "Frame/session IDs, timestamps, named zones, GPS, altitude, speed and drone state."],
    ["Analysis adapter", "Deterministic parser for simulated text; optional image-to-JSON VLM adapter."],
    ["SQLite index", "Frame, event, alert and context tables; B-tree indexes and FTS5 full-text lookup."],
    ["Rule engine", "After-hours presence, possible loitering, repeated appearance and telemetry threshold."],
    ["Context + analyst", "Rolling recent observations, persisted snapshots, indexed history and Q&amp;A tools."],
    ["Dashboard", "Session metrics, alerts, searchable frames, summary and analyst follow-ups."],
]
story += [make_table(comp, [42 * mm, 132 * mm]), PageBreak()]

# PAGE 3
story += [P("3. Implementation Details", "H1x"),
          P("Frame and event indexing", "H2x"),
          P("Each frame is stored once using a stable frame ID and a unique (session, sequence) pair. Each extracted detection becomes an event row with an entity type, label, normalized appearance key, zone, activity, attributes, confidence and source frame ID. Timestamp, zone, event type, session and entity keys are indexed. SQLite FTS5 indexes descriptions, zones and detection text where supported; a LIKE fallback is available.", "Bodyx"),
          P("Visual evidence mapping", "H2x"),
          P("The sample records include a presentation-only display_image_path that maps each frame ID to a synthetic CCTV-style still in assets/demo_frames/. The dashboard shows a gallery and selected-frame preview with timestamp, zone, description and detected labels. This field is kept separate from image_path, which is reserved for genuine inputs to the optional VLM adapter. The generated stills are illustrative UI assets, not footage captured by a drone or proof of VLM recognition.", "Bodyx"),
          P("Temporal context", "H2x"),
          P("The context manager keeps a bounded deque of recent observations (40 by default) and persists a snapshot after each frame. Summaries are rebuilt from durable database records rather than trusting only a model prompt. The analyst can retrieve recent events and alerts, an entity's history, frame matches or the overall session summary.", "Bodyx"),
          P("Alert rules", "H2x")]
rules = [
    ["Rule", "Default logic", "Severity"],
    ["After-hours person", "Person-like observation in a configured restricted zone from 22:00 to 05:00.", "High"],
    ["Possible loitering", "Stationary observations for the same appearance group and zone span at least 10 minutes.", "High"],
    ["Repeated vehicle", "Same appearance-group key appears at least twice in a 24-hour window.", "Medium"],
    ["Altitude threshold", "Reported altitude exceeds the configurable 120 m prototype threshold.", "Medium"],
]
story += [make_table(rules, [36 * mm, 112 * mm, 26 * mm]), Spacer(1, 5 * mm),
          P("The altitude threshold is an illustrative test parameter, not a legal or aviation operating limit. Alert text recommends human verification. Appearance keys group similar descriptions and can produce false associations; they do not identify a person or prove a vehicle's physical identity.", "Smallx"),
          P("Sample scenario and outputs", "H2x"),
          P("The 12-frame scenario includes three blue Ford F150 sightings, a white delivery van, a red sedan, after-hours people at the main gate and warehouse, a stationary person from 23:58 through 00:12 across midnight, an animal at the perimeter and one telemetry altitude-threshold breach.", "Bodyx")]
outputs = [
    ["Query / check", "Observed output"],
    ["Run sample session", "12 frames, 12 events, 6 alerts"],
    ["Ask: What vehicles were seen today?", "5 vehicle observations in 5 frames: blue Ford F150 (3), white van (1), red sedan (1)."],
    ["Loitering alert", "Triggered at 00:12 on December 2, 2026; evidence includes frames 6-8; dwell is about 14 minutes."],
]
story += [make_table(outputs, [58 * mm, 116 * mm]), PageBreak()]

# PAGE 4
story += [P("4. Model and Tool Choices", "H1x"),
          P("Vision-language model strategy", "H2x"),
          P("The actual-image adapter is configured for an OpenAI-compatible vision endpoint (Qwen2.5-VL by default). The pipeline asks for a frame description and structured detections with category, label, attributes, activity and confidence. The adapter is optional so that the supplied simulation can run without model downloads or paid API usage.", "Bodyx"),
          P("Why a generative VLM rather than CLIP alone?", "H2x"),
          P("The required downstream representation includes a natural-language frame narrative and structured event fields. CLIP is useful for image/text similarity and candidate classification, but it would need additional logic to produce event narratives. A BLIP-style captioner is a reasonable captioning option, but structured event extraction would still be a separate step. This is a design rationale only; no comparative model benchmark was run for this prototype.", "Bodyx"),
          P("LangChain agent", "H2x"),
          P("The optional LangChain tool-calling agent exposes four bounded tools: search frames, retrieve entity history, list alerts and retrieve the session summary. The model is instructed to use evidence tools, distinguish observations from inferences, avoid identity claims and recommend human review. A deterministic analyst fallback remains operational without the optional LangChain packages or a model endpoint.", "Bodyx"),
          P("AI-assisted development", "H2x"),
          P("OpenAI ChatGPT assisted with assignment decomposition, feature and architecture planning, code scaffolding, event schema design, rule/test scenario drafting and documentation. The implementation was then organized into independent modules and validated with automated tests and CLI runs. A key refinement was to count only stationary observations for loitering, so a person merely walking past a gate is not automatically treated as loitering. Another refinement changed repeat-vehicle wording to 'similar-looking' and included evidence frame IDs.", "Bodyx"),
          P("No external VLM or LangChain inference was executed in the deterministic validation run. Those integration paths are included in source and are ready to be configured against a compatible endpoint; their actual image-model quality remains unbenchmarked.", "Smallx"),
          P("5. Assumptions", "H1x")]
assumptions = [
    ["Area", "Prototype assumption"],
    ["Input", "Text descriptions simulate the frame content; telemetry is supplied as timestamped structured data."],
    ["Time", "Demo timestamps are timezone-aware Asia/Kolkata (+05:30)."],
    ["Zones", "Main Gate, Garage, Loading Bay, Warehouse, Perimeter and Yard are illustrative property zones."],
    ["Loitering", "10-minute stationary threshold in a restricted zone."],
    ["Repeated vehicle", "At least 2 appearances within 24 hours using visual attributes; not definitive identification."],
    ["Telemetry", "120 m is a configurable demo threshold only; production values must come from approved mission parameters."],
]
story += [make_table(assumptions, [36 * mm, 138 * mm]), PageBreak()]

# PAGE 5
story += [P("6. QA and Validation", "H1x"),
          P("Automated tests", "H2x"),
          P("The delivered pytest suite contains 14 tests. It covers simulated-frame parsing, the mocked VLM-adapter route, stable vehicle appearance keys, frame ingestion, event persistence, full-text truck search, zone/time retrieval, after-hours alerts, repeat-vehicle alerts, midnight-spanning loitering, telemetry thresholds, bounded context snapshots, one-sentence summary generation, analyst follow-up answers, compound multi-intent Q&A and separation of synthetic display assets from VLM input.", "Bodyx"),
          P("Validation results", "H2x")]
qa = [
    ["Validation", "Result"],
    ["pytest", "14 passed"],
    ["Compile check", "Python source and scripts compile successfully"],
    ["CLI demo", "12 frames processed; 6 new alerts"],
    ["SQLite index query", "`truck` search returns indexed Ford F150 frame records"],
    ["Analyst follow-up", "Returns 5 vehicle observations and supports compound vehicle + alert questions with evidence frame IDs"],
    ["Scalability smoke test", "100 / 500 / 1,000 frames at about 222 / 223 / 212 frames per second; 1,000-frame search about 53.7 ms."],
]
story += [make_table(qa, [44 * mm, 130 * mm]), Spacer(1, 5 * mm),
          P("Limitations and improvements", "H2x"),
          bullet("Replace the simulated parser with a validated detector/tracker and calibrated VLM on labelled site-specific footage."),
          bullet("Measure precision, recall, false-positive rate, alert latency, throughput and inference cost; current tests validate logic, not field performance."),
          bullet("Add live drone telemetry transport, camera clock synchronization, network-loss recovery and object-track lifecycle management."),
          bullet("Add semantic retrieval, role-based access, encryption, audit logs, privacy governance and retention controls before any real deployment."),
          bullet("Validate alert thresholds with property owners and applicable operating rules; do not use prototype thresholds operationally."),
          Spacer(1, 5 * mm),
          P("Conclusion", "H2x"),
          P("AEROGUARD demonstrates an end-to-end path from timestamped drone observations to searchable evidence, deterministic alerts, temporal context and analyst Q&amp;A. The key engineering choice is to keep the evidence store and alert logic explicit, while using VLM and LangChain integrations as optional intelligence layers. This makes the prototype reproducible for evaluation and gives a clear path toward testing on real video and telemetry.", "Bodyx"),
          Spacer(1, 5 * mm),
          P("Submission note: the private GitHub repository, collaborator access and narrated screen recordings are handled separately from this report. The demo recording should show frame processing, context summary, analyst recommendations, search/indexing and alert evidence, with a candidate voiceover." , "Smallx")]

# APPENDIX: visual evidence overview
contact_sheet_path = ROOT / "docs" / "demo_frame_contact_sheet.jpg"
if contact_sheet_path.exists():
    contact = Image(str(contact_sheet_path), width=154 * mm, height=166 * mm)
    contact.hAlign = "CENTER"
    story += [PageBreak(), P("Appendix A. Illustrative Frame Gallery", "H1x"),
              P("The following contact sheet previews the 12 synthetic CCTV-style stills bundled with the dashboard. Each tile maps to one sample frame ID (ag-demo-001 through ag-demo-012). They are presentation assets only: the underlying sample detections are derived from text descriptions and telemetry, and these images are not used as VLM input.", "Bodyx"),
              contact,
              P("Use the deployed dashboard's Visual frame evidence gallery and selected-frame preview to inspect each still alongside its timestamp, zone, description and detections. For actual VLM evaluation, process permitted real footage through the separate image_path workflow.", "Smallx")]

doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT)
