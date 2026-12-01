"""Streamlit dashboard for AEROGUARD. Run with `streamlit run dashboard.py`."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from aeroguard.agent import SecurityAnalyst
from aeroguard.config import settings
from aeroguard.context import ContextManager
from aeroguard.demo_data import SESSION_ID
from aeroguard.langchain_agent import LangChainUnavailable, ask_with_langchain
from aeroguard.service import run_demo
from aeroguard.storage import Storage

st.set_page_config(page_title="AEROGUARD | Drone Security Analyst", page_icon="🛰️", layout="wide")
st.title("AEROGUARD")
st.caption("Drone Security Analyst - frame intelligence, temporal context and explainable alerts")


def get_storage() -> Storage:
    return Storage(settings.database_path)


with st.sidebar:
    st.subheader("Demo controls")
    st.caption(f"Database: `{settings.database_path}`")
    if st.button("Run / reset sample surveillance session", type="primary", use_container_width=True):
        run_demo(reset=True)
        st.success("Sample session processed.")
        st.rerun()
    if st.button("Refresh dashboard", use_container_width=True):
        st.rerun()
    st.divider()
    st.caption("Sample session")
    st.code(SESSION_ID, language="text")
    st.caption("To use real images, configure the optional VLM endpoint and process frames with image_path set.")

storage = get_storage()
context = ContextManager(storage)
analyst = SecurityAnalyst(storage, context)
summary = context.summarize(SESSION_ID)
alerts = storage.list_alerts(session_id=SESSION_ID, limit=1000)
frames = storage.search_frames(session_id=SESSION_ID, limit=1000)
events = storage.list_events(session_id=SESSION_ID, limit=10000)

if not frames:
    st.info("No sample data found yet. Use **Run / reset sample surveillance session** in the sidebar.")
else:
    columns = st.columns(4)
    columns[0].metric("Indexed frames", summary.frame_count)
    columns[1].metric("Detected events", summary.event_count)
    columns[2].metric("Alerts", summary.alert_count)
    columns[3].metric("Vehicle appearance groups", summary.unique_vehicle_groups)

    st.subheader("Daily intelligence summary")
    st.write(summary.one_sentence_summary)
    st.caption(f"Coverage: {summary.period_start} to {summary.period_end}")

    st.divider()
    st.subheader("Visual frame evidence")
    st.caption(
        "Illustrative synthetic CCTV-style stills linked to the simulated frame records. "
        "These images are presentation assets, not real drone footage and are not used as VLM input."
    )
    with st.expander(f"Browse visual evidence · {len(frames)} frames", expanded=True):
        for start in range(0, len(frames), 3):
            gallery_columns = st.columns(3, gap="medium")
            for column, frame in zip(gallery_columns, frames[start:start + 3]):
                image_rel = frame.get("display_image_path")
                image_file = (Path(__file__).resolve().parent / image_rel) if image_rel else None
                with column:
                    if image_file and image_file.is_file():
                        st.image(
                            str(image_file),
                            caption=f"{frame['frame_id']} · {frame['zone']}",
                            use_container_width=True,
                        )
                    else:
                        st.info(f"No visual asset available for {frame['frame_id']}")
                    labels = ", ".join(item["label"] for item in frame["detections"]) or "No objects"
                    st.markdown(f"**{frame['captured_at']}**")
                    st.caption(frame["description"])
                    st.caption(f"Observed: {labels}")

    left, right = st.columns([1.15, 0.85])
    with left:
        st.subheader("Security alerts")
        if alerts:
            alert_frame = pd.DataFrame([
                {
                    "Time": a["triggered_at"], "Severity": a["severity"].upper(),
                    "Alert": a["title"], "Evidence": ", ".join(a["evidence_frame_ids"]),
                    "Recommendation": a["recommendation"],
                }
                for a in alerts
            ])
            st.dataframe(alert_frame, use_container_width=True, hide_index=True)
        else:
            st.success("No rule-based alerts in this session.")
    with right:
        st.subheader("Object observations")
        if summary.objects:
            st.bar_chart(pd.DataFrame({"Observations": summary.objects}))
        st.subheader("Activity by zone")
        if summary.zones:
            st.bar_chart(pd.DataFrame({"Observations": summary.zones}))

    st.divider()
    st.subheader("Frame index")
    search_col, zone_col, type_col = st.columns([2, 1, 1])
    query = search_col.text_input("Search descriptions or objects", placeholder="e.g. Ford F150, truck, person")
    zone_options = ["All"] + sorted({row["zone"] for row in frames})
    selected_zone = zone_col.selectbox("Zone", zone_options)
    type_options = ["All", "person", "vehicle", "animal", "drone", "other"]
    selected_type = type_col.selectbox("Object type", type_options)
    filtered = storage.search_frames(
        query=query or None,
        zone=None if selected_zone == "All" else selected_zone,
        object_type=None if selected_type == "All" else selected_type,
        session_id=SESSION_ID,
        limit=1000,
    )
    display = pd.DataFrame([
        {
            "Frame": row["frame_id"], "Time": row["captured_at"], "Zone": row["zone"],
            "Description": row["description"],
            "Objects": ", ".join(item["label"] for item in row["detections"]),
            "Altitude (m)": row["altitude_m"],
        }
        for row in filtered
    ])
    st.dataframe(display, use_container_width=True, hide_index=True)
    st.caption(f"Showing {len(filtered)} indexed frame(s). Search uses SQLite FTS5 when available, with a LIKE fallback.")
    if filtered:
        frame_labels = {
            f"{row['frame_id']} · {row['zone']} · {row['captured_at']}": row
            for row in filtered
        }
        selected_frame_label = st.selectbox(
            "Inspect visual evidence for a matching frame",
            options=list(frame_labels),
            key="frame_evidence_selector",
        )
        selected_frame = frame_labels[selected_frame_label]
        selected_rel = selected_frame.get("display_image_path")
        selected_image = (Path(__file__).resolve().parent / selected_rel) if selected_rel else None
        preview_col, details_col = st.columns([1.25, 1])
        with preview_col:
            if selected_image and selected_image.is_file():
                st.image(str(selected_image), use_container_width=True)
            else:
                st.info("No visual evidence image is linked to this frame.")
        with details_col:
            st.markdown(f"**{selected_frame['frame_id']}**")
            st.write(selected_frame["description"])
            st.caption(f"Zone: {selected_frame['zone']} · Altitude: {selected_frame['altitude_m']} m")
            st.caption("Image type: synthetic illustrative demo still")

    st.divider()
    st.subheader("Ask the security analyst")
    question = st.text_input(
        "Ask a question about this surveillance session",
        placeholder="What vehicles were seen today? Were there any after-hours alerts?",
    )
    use_langchain = st.checkbox("Use LangChain tool-calling agent (requires configured LLM endpoint)", value=False)
    if st.button("Ask analyst", disabled=not question):
        with st.spinner("Retrieving indexed context..."):
            if use_langchain:
                try:
                    answer = ask_with_langchain(storage, SESSION_ID, question)
                except Exception as exc:
                    st.warning(f"LangChain agent unavailable: {exc}. Showing evidence-grounded fallback.")
                    answer = analyst.answer(SESSION_ID, question)
            else:
                answer = analyst.answer(SESSION_ID, question)
        st.markdown(answer)
        if use_langchain:
            st.caption("Response mode: LangChain tool-calling agent over indexed evidence.")
        else:
            st.caption("Response mode: deterministic, evidence-grounded retrieval; no external LLM was invoked.")

    with st.expander("Recent context snapshot"):
        snapshot = storage.latest_context_snapshot(SESSION_ID)
        st.json(snapshot["context"] if snapshot else {})

st.caption("Prototype only. Appearance grouping is not identity verification; alerts require human review.")
