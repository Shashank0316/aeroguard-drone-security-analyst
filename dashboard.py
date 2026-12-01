"""Polished Streamlit dashboard for the AEROGUARD drone-security prototype."""

from __future__ import annotations

import html
import os
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from aeroguard.agent import SecurityAnalyst
from aeroguard.config import settings
from aeroguard.context import ContextManager
from aeroguard.demo_data import SESSION_ID
from aeroguard.langchain_agent import ask_with_langchain
from aeroguard.public_urls import public_static_url
from aeroguard.service import run_demo
from aeroguard.storage import Storage

ROOT = Path(__file__).resolve().parent

st.set_page_config(
    page_title="AEROGUARD | Drone Security Intelligence",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Streamlit's native theme is configured in .streamlit/config.toml. These small,
# scoped styles add scroll reveal, soft hover states, and the requested visual polish.
st.markdown(
    """
    <style>
    :root {
      --ag-bg: #090d14;
      --ag-surface: rgba(18, 25, 38, 0.88);
      --ag-surface-2: rgba(23, 32, 48, 0.76);
      --ag-border: rgba(151, 170, 202, 0.15);
      --ag-text: #eef2fa;
      --ag-muted: #9aa8bd;
      --ag-lilac: #a8a4ff;
      --ag-cyan: #83d8e8;
      --ag-green: #77d9b2;
      --ag-amber: #f0c47c;
      --ag-red: #ff8d9b;
    }

    html { scroll-behavior: smooth; }
    [data-testid="stAppViewContainer"] {
      background:
        radial-gradient(ellipse at 7% 0%, rgba(87, 103, 170, .20), transparent 35%),
        radial-gradient(ellipse at 92% 16%, rgba(49, 128, 148, .12), transparent 32%),
        linear-gradient(160deg, #0a0e17 0%, #090d14 46%, #0b111b 100%);
      color: var(--ag-text);
    }
    [data-testid="stHeader"] {
      background: rgba(9, 13, 20, .76);
      backdrop-filter: blur(18px);
    }
    [data-testid="stSidebar"] {
      background: linear-gradient(180deg, #111827 0%, #0c121d 100%);
      border-right: 1px solid var(--ag-border);
    }
    [data-testid="stSidebar"] > div:first-child { background: transparent; }
    .block-container {
      box-sizing: border-box;
      width: 100%;
      max-width: 1480px;
      /* Community Cloud's floating toolbar overlays the top of the viewport.
         Keep the first rounded panel comfortably below it. */
      padding-top: clamp(4.25rem, 7vh, 5rem) !important;
      padding-bottom: 5rem !important;
      padding-left: clamp(1rem, 2.5vw, 2.5rem);
      padding-right: clamp(1rem, 2.5vw, 2.5rem);
      overflow: visible;
    }
    [data-testid="stMainBlockContainer"] { overflow: visible; scroll-padding-top: 5rem; }
    [data-testid="stAppViewContainer"] { overflow-x: clip; }
    h1, h2, h3, h4 { letter-spacing: -0.035em; }
    h1 { font-size: clamp(2.5rem, 5vw, 4.1rem) !important; font-weight: 760 !important; }
    h2 { font-weight: 680 !important; }
    p, li, label { color: var(--ag-text); }
    small, [data-testid="stCaptionContainer"] { color: var(--ag-muted) !important; }

    .ag-hero {
      position: relative;
      overflow: hidden;
      border: 1px solid rgba(165, 178, 221, .20);
      border-radius: 30px;
      padding: clamp(1.35rem, 3vw, 2.55rem);
      box-sizing: border-box;
      width: 100%;
      margin: .7rem 0 1.5rem 0;
      background:
        radial-gradient(circle at 87% 18%, rgba(137, 145, 255, .24), transparent 30%),
        radial-gradient(circle at 72% 100%, rgba(70, 174, 190, .16), transparent 31%),
        linear-gradient(125deg, rgba(29, 39, 61, .96), rgba(13, 21, 34, .92) 54%, rgba(12, 25, 34, .96));
      box-shadow: 0 24px 70px rgba(0, 0, 0, .22), inset 0 1px 0 rgba(255,255,255,.05);
    }
    .ag-hero:after {
      content: "";
      position: absolute;
      width: 260px; height: 260px;
      right: -90px; bottom: -165px;
      border: 1px solid rgba(166, 178, 255, .22);
      border-radius: 50%;
      box-shadow: 0 0 0 22px rgba(166,178,255,.025), 0 0 0 48px rgba(166,178,255,.02);
      pointer-events: none;
    }
    .ag-eyebrow {
      display: inline-flex; align-items: center; gap: .5rem;
      color: #c4c9ff; font-size: .72rem; letter-spacing: .16em;
      font-weight: 750; text-transform: uppercase;
    }
    .ag-status-dot {
      display: inline-block; width: 7px; height: 7px; border-radius: 50%;
      background: var(--ag-green); box-shadow: 0 0 12px rgba(119,217,178,.9);
    }
    .ag-hero h1 { margin: .55rem 0 .2rem 0; color: #f7f8ff; }
    .ag-hero p { color: #b5bfd2; max-width: 760px; margin: .25rem 0 0 0; font-size: 1.04rem; }
    .ag-hero-meta { display:flex; gap:.55rem; flex-wrap:wrap; margin-top:1.25rem; }
    .ag-pill {
      display:inline-flex; align-items:center; gap:.38rem;
      border:1px solid rgba(191,202,236,.18); border-radius:999px;
      padding:.32rem .72rem; background:rgba(255,255,255,.055);
      color:#d4dced; font-size:.73rem; letter-spacing:.035em;
    }
    .ag-pill-green { color:#a5f0d0; border-color:rgba(119,217,178,.25); background:rgba(64,163,127,.09); }
    .ag-pill-amber { color:#f5d49c; border-color:rgba(240,196,124,.25); background:rgba(177,124,48,.09); }
    .ag-section-kicker { color:var(--ag-lilac); font-size:.69rem; letter-spacing:.15em; font-weight:750; text-transform:uppercase; margin-bottom:.3rem; }
    .ag-section-title { font-size:1.45rem; line-height:1.2; font-weight:720; letter-spacing:-.035em; margin:0 0 .28rem 0; color:#f0f3fb; }
    .ag-section-subtitle { color:var(--ag-muted); font-size:.88rem; margin:0 0 .9rem 0; }
    .ag-muted { color:var(--ag-muted); }
    .ag-alert-chip {
      display:inline-block; border-radius:999px; padding:.24rem .62rem;
      font-weight:800; font-size:.68rem; letter-spacing:.09em;
    }
    .ag-high { color:#ffb3bd; background:rgba(196,72,92,.16); border:1px solid rgba(255,141,155,.22); }
    .ag-medium { color:#f4d39a; background:rgba(184,131,54,.15); border:1px solid rgba(240,196,124,.22); }
    .ag-low { color:#9ce5cf; background:rgba(58,151,117,.14); border:1px solid rgba(119,217,178,.2); }
    .ag-frame-meta { color:#9eabc0; font-size:.74rem; letter-spacing:.025em; }
    .ag-frame-title { color:#eef2fa; font-size:.94rem; font-weight:700; margin:.3rem 0 .1rem 0; }
    .ag-footnote {
      border-top:1px solid var(--ag-border); margin-top:2.4rem; padding-top:1rem;
      color:#94a1b5; font-size:.77rem; line-height:1.55;
    }

    /* Keyed Streamlit containers give these styles stable targets. */
    .st-key-daily-summary, .st-key-visual-gallery, .st-key-alerts-panel,
    .st-key-analytics-panel, .st-key-frame-index, .st-key-analyst-panel,
    .st-key-context-panel, .st-key-docs-panel {
      box-sizing: border-box;
      min-width: 0;
      max-width: 100%;
      border: 1px solid var(--ag-border);
      border-radius: 24px;
      padding: 1.15rem 1.25rem;
      background: linear-gradient(145deg, rgba(21,29,43,.92), rgba(14,21,32,.88));
      box-shadow: 0 16px 42px rgba(0,0,0,.13), inset 0 1px 0 rgba(255,255,255,.025);
      transition: transform .28s ease, border-color .28s ease, box-shadow .28s ease;
      margin-bottom: 1.1rem;
    }
    .st-key-daily-summary:hover, .st-key-visual-gallery:hover,
    .st-key-alerts-panel:hover, .st-key-analytics-panel:hover,
    .st-key-frame-index:hover, .st-key-analyst-panel:hover,
    .st-key-context-panel:hover, .st-key-docs-panel:hover {
      transform: translateY(-1px);
      border-color: rgba(168,164,255,.32);
      box-shadow: 0 20px 48px rgba(0,0,0,.18), 0 0 28px rgba(119,130,220,.045);
    }
    [class*="st-key-metric-"] {
      border:1px solid var(--ag-border); border-radius:20px;
      padding:.65rem .85rem; background:linear-gradient(145deg,rgba(25,34,51,.9),rgba(14,21,32,.9));
      transition:transform .25s ease,border-color .25s ease;
    }
    [class*="st-key-metric-"]:hover { transform:translateY(-3px); border-color:rgba(131,216,232,.33); }
    [data-testid="stMetricLabel"] { color:#aebbd0 !important; font-size:.82rem !important; }
    [data-testid="stMetricValue"] { color:#f4f6ff !important; font-weight:750 !important; }
    [data-testid="stImage"] img { border-radius:17px; border:1px solid rgba(160,176,209,.15); }
    [data-testid="stDataFrame"] { border:1px solid var(--ag-border); border-radius:16px; overflow:hidden; }
    [data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea,
    [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
    [data-testid="stDateInput"] input {
      border-radius:13px !important; background:rgba(255,255,255,.035) !important;
      border-color:rgba(156,174,210,.2) !important;
    }
    .stButton > button, .stDownloadButton > button {
      border-radius:13px !important; font-weight:650 !important;
      transition:transform .2s ease, box-shadow .2s ease, border-color .2s ease !important;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
      transform:translateY(-2px); box-shadow:0 8px 22px rgba(105,123,205,.16);
    }
    [data-testid="stSidebar"] .stButton > button { border-radius:13px !important; }
    [data-testid="stExpander"] { border-radius:15px !important; border-color:var(--ag-border) !important; }

    /* Scroll-linked entrance animation in modern browsers; hover transitions are the fallback. */
    @keyframes ag-reveal {
      from { opacity:0; transform:translateY(24px); filter:blur(4px); }
      to { opacity:1; transform:translateY(0); filter:blur(0); }
    }
    @supports (animation-timeline: view()) {
      .st-key-daily-summary, .st-key-visual-gallery, .st-key-alerts-panel,
      .st-key-analytics-panel, .st-key-frame-index, .st-key-analyst-panel,
      .st-key-context-panel, .st-key-docs-panel {
        animation:ag-reveal linear both;
        animation-timeline:view();
        animation-range:entry 0% entry 42%;
      }
    }
    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after { scroll-behavior:auto !important; animation:none !important; transition:none !important; }
    }
    @media (max-width: 720px) {
      .block-container { padding-top:3.75rem !important; padding-left:1rem; padding-right:1rem; }
      .ag-hero { border-radius:22px; }
      .st-key-daily-summary, .st-key-visual-gallery, .st-key-alerts-panel,
      .st-key-analytics-panel, .st-key-frame-index, .st-key-analyst-panel,
      .st-key-context-panel, .st-key-docs-panel { padding:.9rem; border-radius:19px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def safe_asset_path(relative_path: str | None) -> Path | None:
    """Resolve a bundled presentation image without allowing path traversal."""
    if not relative_path:
        return None
    candidate = (ROOT / relative_path).resolve()
    try:
        candidate.relative_to(ROOT.resolve())
    except ValueError:
        return None
    return candidate if candidate.is_file() else None


def section_heading(kicker: str, title: str, subtitle: str) -> None:
    st.markdown(
        f"<div class='ag-section-kicker'>{html.escape(kicker)}</div>"
        f"<div class='ag-section-title'>{html.escape(title)}</div>"
        f"<div class='ag-section-subtitle'>{html.escape(subtitle)}</div>",
        unsafe_allow_html=True,
    )


def severity_class(severity: str) -> str:
    return {"high": "ag-high", "medium": "ag-medium", "low": "ag-low"}.get(
        str(severity).lower(), "ag-medium"
    )


def get_storage() -> Storage:
    return Storage(settings.database_path)


# Sidebar: persistent operator controls, deliberately separated from evaluator-facing content.
with st.sidebar:
    st.markdown(
        """
        <div style="padding:.35rem .1rem 1rem .1rem">
          <div style="font-size:.7rem;letter-spacing:.18em;color:#a8a4ff;font-weight:800">AEROGUARD / FIELD INTELLIGENCE</div>
          <div style="font-size:1.35rem;font-weight:760;letter-spacing:-.04em;margin-top:.3rem">Operations desk</div>
          <div style="color:#92a1b8;font-size:.8rem;margin-top:.2rem">Docked drone · property monitoring</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<span class='ag-pill ag-pill-green'>● SIMULATION MODE</span>", unsafe_allow_html=True)
    st.caption(f"Session · `{SESSION_ID}`")
    st.caption(f"Database · `{settings.database_path}`")
    st.divider()
    if st.button("Run / reset sample session", type="primary", use_container_width=True):
        run_demo(reset=True)
        st.session_state["ag_last_run_message"] = "Sample surveillance session processed successfully."
        st.rerun()
    if st.button("Refresh dashboard", use_container_width=True):
        st.rerun()
    if st.session_state.get("ag_last_run_message"):
        st.success(st.session_state["ag_last_run_message"])
    st.divider()
    st.markdown("**Quick guide**")
    st.markdown(
        "<div style='color:#9aa8bd;font-size:.82rem;line-height:1.65'>"
        "1. Run the sample session.<br>"
        "2. Review frame evidence and alerts.<br>"
        "3. Search by object, zone or date.<br>"
        "4. Ask the analyst for a session recap."
        "</div>",
        unsafe_allow_html=True,
    )
    st.divider()
    st.caption("Production integrations are optional. This hosted demo uses deterministic simulated observations.")

storage = get_storage()
context = ContextManager(storage)
analyst = SecurityAnalyst(storage, context)
summary = context.summarize(SESSION_ID)
alerts = storage.list_alerts(session_id=SESSION_ID, limit=1000)
frames = storage.search_frames(session_id=SESSION_ID, limit=1000)

# Hero header
st.markdown(
    """
    <div class="ag-hero">
      <div class="ag-eyebrow"><span class="ag-status-dot"></span> PROPERTY SECURITY INTELLIGENCE · PROTOTYPE</div>
      <h1>AEROGUARD</h1>
      <p>From aerial observations to a searchable security story. Review frame evidence, understand activity over time, and inspect explainable alerts in one calm workspace.</p>
      <div class="ag-hero-meta">
        <span class="ag-pill ag-pill-green">● Pipeline ready</span>
        <span class="ag-pill">12-frame sample scenario</span>
        <span class="ag-pill">SQLite evidence index</span>
        <span class="ag-pill ag-pill-amber">Illustrative simulation · not live flight data</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

if not frames:
    with st.container(border=True, key="empty-state-panel"):
        section_heading(
            "START HERE", "No session data yet", "Run the reproducible surveillance sample from the left operations panel."
        )
        st.info("AEROGUARD is deployed and ready. Select **Run / reset sample session** to ingest the 12 simulated frames and generate the rule-based alerts.")
else:
    # Metrics row
    metrics = [
        ("Indexed frames", summary.frame_count, "Frame records stored"),
        ("Detected events", summary.event_count, "Structured observations"),
        ("Security alerts", summary.alert_count, "Rule-triggered for review"),
        ("Vehicle groups", summary.unique_vehicle_groups, "Appearance-based only"),
    ]
    metric_cols = st.columns(4, gap="medium")
    for idx, (label, value, detail) in enumerate(metrics):
        with metric_cols[idx]:
            with st.container(key=f"metric-{idx}", border=True):
                st.metric(label, value)
                st.caption(detail)

    # Summary
    with st.container(key="daily-summary", border=True):
        section_heading(
            "01 / DAILY BRIEF", "Daily intelligence summary",
            "A compact narrative assembled from the session's indexed frames, events and alerts."
        )
        st.markdown(f"<div style='font-size:1.02rem;line-height:1.7;color:#e7edf8'>{html.escape(summary.one_sentence_summary)}</div>", unsafe_allow_html=True)
        st.markdown(
            f"<div class='ag-hero-meta'><span class='ag-pill'>Coverage · {html.escape(str(summary.period_start))} → {html.escape(str(summary.period_end))}</span>"
            f"<span class='ag-pill'>Context window · 40 recent observations</span></div>",
            unsafe_allow_html=True,
        )

    # Frame evidence gallery
    with st.container(key="visual-gallery", border=True):
        section_heading(
            "02 / VISUAL EVIDENCE", "Frame gallery",
            "Twelve illustrative CCTV-style stills mapped to the simulated frame IDs. Select a frame below to inspect its complete record."
        )
        st.markdown(
            "<span class='ag-pill ag-pill-amber'>SYNTHETIC DISPLAY ASSETS · NOT DRONE FOOTAGE · NOT VLM OUTPUT</span>",
            unsafe_allow_html=True,
        )
        gallery_cols = st.columns(3, gap="large")
        for index, frame in enumerate(frames):
            column = gallery_cols[index % 3]
            with column:
                with st.container(border=True, key=f"frame-card-{frame['frame_id']}"):
                    image_file = safe_asset_path(frame.get("display_image_path"))
                    if image_file:
                        st.image(str(image_file), use_container_width=True)
                    else:
                        st.info(f"No display still is bundled for {frame['frame_id']}.")
                    st.markdown(f"<div class='ag-frame-title'>{html.escape(frame['frame_id'])} · {html.escape(frame['zone'])}</div>", unsafe_allow_html=True)
                    st.markdown(f"<div class='ag-frame-meta'>{html.escape(frame['captured_at'])}</div>", unsafe_allow_html=True)
                    st.caption(frame["description"])
                    labels = ", ".join(item["label"] for item in frame["detections"]) or "No parsed objects"
                    st.caption(f"Observed labels · {labels}")

    # Alerts and analytics
    alert_col, analytics_col = st.columns([1.12, 0.88], gap="large")
    with alert_col:
        with st.container(key="alerts-panel", border=True):
            section_heading("03 / RULE ENGINE", "Security & safety alerts", "Each alert includes a reason, severity, recommendation and evidence frames.")
            if not alerts:
                st.success("No rule-based alerts were generated in this session.")
            else:
                for index, alert in enumerate(alerts):
                    with st.container(border=True, key=f"alert-card-{index}"):
                        header_cols = st.columns([0.22, 0.78])
                        with header_cols[0]:
                            st.markdown(
                                f"<span class='ag-alert-chip {severity_class(alert['severity'])}'>{html.escape(alert['severity'].upper())}</span>",
                                unsafe_allow_html=True,
                            )
                        with header_cols[1]:
                            st.markdown(f"**{html.escape(alert['title'])}**")
                            st.caption(alert["triggered_at"])
                        st.write(alert["message"])
                        st.caption(f"Evidence · {', '.join(alert.get('evidence_frame_ids') or [])}")
                        if alert.get("recommendation"):
                            st.caption(f"Suggested review · {alert['recommendation']}")
    with analytics_col:
        with st.container(key="analytics-panel", border=True):
            section_heading("04 / PROPERTY PULSE", "Observation analytics", "A high-level view of event distribution across objects and zones.")
            if summary.objects:
                st.markdown("**Object observations**")
                st.bar_chart(pd.DataFrame({"Observations": summary.objects}), height=240)
            if summary.zones:
                st.markdown("**Activity by zone**")
                st.bar_chart(pd.DataFrame({"Observations": summary.zones}), height=270)

    # Frame index
    with st.container(key="frame-index", border=True):
        section_heading(
            "05 / SEARCHABLE HISTORY", "Frame index",
            "Search descriptions and detected labels, then narrow the result by zone, object type and capture date."
        )
        search_col, zone_col, type_col = st.columns([2, 1, 1], gap="medium")
        query = search_col.text_input("Search object or description", placeholder="e.g. Ford F150, truck, person", key="frame-search")
        zone_options = ["All zones"] + sorted({row["zone"] for row in frames})
        selected_zone = zone_col.selectbox("Property zone", zone_options, key="frame-zone")
        type_options = ["All types", "person", "vehicle", "animal", "drone", "other"]
        selected_type = type_col.selectbox("Object type", type_options, key="frame-type")
        date_col_a, date_col_b, date_col_c = st.columns([1, 1, 1.6], gap="medium")
        frame_dates = [datetime.fromisoformat(row["captured_at"]).date() for row in frames]
        start_date = date_col_a.date_input("From date", value=min(frame_dates), key="frame-start-date")
        end_date = date_col_b.date_input("To date", value=max(frame_dates), key="frame-end-date")
        if start_date > end_date:
            st.warning("The start date must be on or before the end date.")
            date_valid = False
        else:
            date_valid = True
        date_col_c.markdown("<div class='ag-frame-meta' style='padding-top:2rem'>SQLite FTS5 full-text search when available, with a LIKE fallback.</div>", unsafe_allow_html=True)
        start_at = f"{start_date.isoformat()}T00:00:00" if date_valid else None
        end_at = f"{end_date.isoformat()}T23:59:59" if date_valid else None
        filtered = storage.search_frames(
            query=query or None,
            zone=None if selected_zone == "All zones" else selected_zone,
            object_type=None if selected_type == "All types" else selected_type,
            start_at=start_at,
            end_at=end_at,
            session_id=SESSION_ID,
            limit=1000,
        ) if date_valid else []
        display = pd.DataFrame([
            {
                "Frame": row["frame_id"], "Captured at": row["captured_at"], "Zone": row["zone"],
                "Description": row["description"],
                "Objects": ", ".join(item["label"] for item in row["detections"]),
                "Altitude (m)": row["altitude_m"],
            }
            for row in filtered
        ])
        st.dataframe(display, use_container_width=True, hide_index=True)
        st.caption(f"{len(filtered)} indexed frame(s) match the selected filters.")
        if filtered:
            frame_labels = {
                f"{row['frame_id']} · {row['zone']} · {row['captured_at']}": row
                for row in filtered
            }
            selected_label = st.selectbox("Inspect a matching frame", list(frame_labels), key="selected-frame-preview")
            selected_frame = frame_labels[selected_label]
            selected_image = safe_asset_path(selected_frame.get("display_image_path"))
            preview, details = st.columns([1.2, 1], gap="large")
            with preview:
                if selected_image:
                    st.image(str(selected_image), use_container_width=True)
                else:
                    st.info("No image asset is linked to this frame.")
            with details:
                st.markdown(f"### {html.escape(selected_frame['frame_id'])}")
                st.write(selected_frame["description"])
                st.caption(f"Zone · {selected_frame['zone']}")
                st.caption(f"Captured · {selected_frame['captured_at']}")
                st.caption(f"Altitude · {selected_frame['altitude_m']} m")
                detections = selected_frame["detections"]
                if detections:
                    st.markdown("**Structured detections**")
                    for detection in detections:
                        st.markdown(
                            f"- **{html.escape(detection['entity_type'])}** · {html.escape(detection['label'])} · confidence {detection['confidence']:.2f}"
                        )
                st.caption("Display still provenance · synthetic illustrative asset; not VLM input.")
        else:
            st.info("No frames match the current search and filters.")

    # Analyst Q&A
    with st.container(key="analyst-panel", border=True):
        section_heading(
            "06 / INVESTIGATION ASSISTANT", "Ask the security analyst",
            "Ask about objects, repeated appearances, zone activity, after-hours alerts or the overall session. Answers are grounded in indexed records."
        )
        question = st.text_area(
            "Your question",
            placeholder="What vehicles were seen? Were there after-hours alerts? Show the evidence frames and recommendations.",
            height=92,
            key="analyst-question",
        )
        use_langchain = st.checkbox(
            "Use LangChain tool-calling agent (requires a configured chat-model endpoint)",
            value=False,
            key="use-langchain-agent",
        )
        if st.button("Ask analyst", type="primary", disabled=not question.strip(), key="ask-analyst-button"):
            with st.spinner("Retrieving frame, event and alert evidence..."):
                if use_langchain:
                    try:
                        answer = ask_with_langchain(storage, SESSION_ID, question)
                        st.session_state["ag_analyst_mode"] = "LangChain tool-calling agent"
                    except Exception as exc:  # Keep the evidence-grounded path available if the model is offline.
                        st.warning(f"LangChain agent unavailable: {exc}. Using deterministic evidence retrieval instead.")
                        answer = analyst.answer(SESSION_ID, question)
                        st.session_state["ag_analyst_mode"] = "Deterministic evidence-grounded retrieval"
                else:
                    answer = analyst.answer(SESSION_ID, question)
                    st.session_state["ag_analyst_mode"] = "Deterministic evidence-grounded retrieval"
                st.session_state["ag_analyst_answer"] = answer
        if st.session_state.get("ag_analyst_answer"):
            st.markdown("#### Analyst response")
            st.markdown(st.session_state["ag_analyst_answer"])
            st.caption(f"Response mode · {st.session_state.get('ag_analyst_mode', 'Evidence-grounded retrieval')}")

    # Persisted context and the assignment report.
    with st.container(key="context-panel", border=True):
        section_heading("07 / SESSION MEMORY", "Recent context snapshot", "The rolling working context is bounded; durable frame, event and alert history remains in SQLite.")
        snapshot = storage.latest_context_snapshot(SESSION_ID)
        with st.expander("Inspect context JSON", expanded=False):
            st.json(snapshot["context"] if snapshot else {})

    report_path = ROOT / "reports" / "AEROGUARD_Technical_Report.pdf"
    static_report_path = ROOT / "static" / "AEROGUARD_Technical_Report.pdf"
    with st.container(key="docs-panel", border=True):
        section_heading("08 / PROJECT DOCUMENTATION", "Technical report & design notes", "Open the technical report and supporting architecture, QA and feature documentation.")
        doc_col, arch_col, test_col = st.columns(3, gap="medium")
        if report_path.is_file():
            with doc_col:
                st.download_button(
                    "Download technical report (PDF)",
                    data=report_path.read_bytes(),
                    file_name="AEROGUARD_Technical_Report.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )
                if static_report_path.is_file():
                    try:
                        public_app_override = os.getenv("AEROGUARD_PUBLIC_APP_URL")
                        try:
                            public_app_override = st.secrets.get(
                                "AEROGUARD_PUBLIC_APP_URL", public_app_override
                            )
                        except Exception:
                            # Secrets are optional for the default configured app origin.
                            pass
                        report_url = public_static_url(static_report_path.name, public_app_override)
                        st.link_button(
                            "Open shareable PDF report",
                            url=report_url,
                            help="Opens the absolute public PDF URL in a new browser tab. Use this exact URL in the submission portal after public-access verification.",
                            use_container_width=True,
                            icon=":material/open_in_new:",
                        )
                        st.caption("Exact Documentation Link for the portal:")
                        st.code(report_url, language=None)
                    except ValueError as exc:
                        st.error(f"The public report URL is not configured correctly: {exc}")
                else:
                    st.warning("The hosted static PDF is missing. The download button above remains available; redeploy with static/AEROGUARD_Technical_Report.pdf included.")
        with arch_col:
            st.markdown("**Architecture**")
            st.caption("System flow, storage design and component responsibilities are documented in docs/architecture.md.")
        with test_col:
            st.markdown("**QA documentation**")
            st.caption("Test scenarios, expected behavior, validation boundaries and scalability results are in docs/testing.md.")

# Persistent footer / safety note
st.markdown(
    """
    <div class="ag-footnote">
      <strong>AEROGUARD prototype note.</strong> The default hosted scenario is simulated. The visual gallery contains synthetic display assets and is not live drone footage or VLM output. Appearance grouping is not identity verification. Rule alerts are decision-support signals and require human review. The configured telemetry threshold is a prototype setting, not a flight-safety or regulatory limit.
    </div>
    """,
    unsafe_allow_html=True,
)
