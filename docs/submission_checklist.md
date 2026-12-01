# Final FlytBase Submission Checklist

This checklist follows the submission fields and requirements in the assignment. Complete the remaining manual items only after validating the final commit and live app.

## 1. Code — private GitHub repository

- [ ] Repository: `https://github.com/Shashank0316/aeroguard-drone-security-analyst`.
- [ ] Repository visibility is **Private**.
- [ ] Root contains `dashboard.py`, `requirements.txt`, `pyproject.toml`, `.streamlit/config.toml`, `src/aeroguard/`, `assets/demo_frames/`, `tests/`, `docs/` and `reports/`.
- [ ] VLM adapter, LangChain agent, context manager and test scripts are present.
- [ ] `assignments@flytbase.com` is added as a collaborator and access is confirmed.
- [ ] No `.env`, API keys, database files, caches or confidential source assignment PDF are committed.

## 2. Deployment — Streamlit Community Cloud

- [ ] App points to the private repository, `main` branch and `dashboard.py` entrypoint.
- [ ] Python 3.11 is selected.
- [ ] Build/deployment logs show a successful start.
- [ ] Sample run produces 12 frames, 12 events and 6 alerts.
- [ ] Visual gallery loads all 12 illustrative assets.
- [ ] Search for `Ford F150` returns sample frames 001–003.
- [ ] Compound analyst question returns vehicle observations and alert evidence.
- [ ] App is accessible to the evaluator. If the portal requires an anyone-with-the-link URL, set Streamlit app sharing to public while leaving GitHub private.
- [ ] Public URL is opened in an incognito/private browser window before copying it to the portal.

## 3. Comprehensive documentation

- [ ] README contains setup/running instructions, architecture/design rationale, AI-tool workflow, testing and limitations.
- [ ] Architecture diagram and design artifacts are included in `docs/`.
- [ ] Testing documentation includes scenarios, expected results and scalability measurements.
- [ ] PDF report is included at `reports/AEROGUARD_Technical_Report.pdf`.
- [ ] Preferred Documentation Link: `https://aeroguard-drone-security-analyst.streamlit.app/app/static/AEROGUARD_Technical_Report.pdf` (static serving is enabled and the report is committed under `static/`). The dashboard uses an absolute `st.link_button` URL to prevent Community Cloud's internal `/~/+/` path from being prefixed. Open this exact URL in an incognito browser and confirm the PDF loads. Never submit a URL containing `/~/+/`.
- [ ] Verify the direct PDF route in a signed-out/incognito browser. If the absolute route is unavailable, upload the PDF to Google Drive and set General access to **Anyone with the link — Viewer**.

## 4. Videos — mandatory, candidate-recorded

- [ ] Record one or more screen recordings with the candidate's own voiceover.
- [ ] Show frame processing, descriptions and telemetry context.
- [ ] Show the visual frame gallery and selected-frame details, identifying the stills as synthetic illustrative assets.
- [ ] Show context snapshots and the one-sentence summary.
- [ ] Show analyst follow-up questions, evidence-based answers and recommendations.
- [ ] Show frame search by object/description, zone and date.
- [ ] Show security alerts, severity, timestamps and supporting frame IDs.
- [ ] Run and show `python scripts/benchmark_pipeline.py --sizes 100,500,1000` for the scalability segment.
- [ ] Explain the optional VLM and LangChain paths and distinguish them from the hosted deterministic simulation.
- [ ] Upload video(s), set view access, and add the link(s) to the report/email and portal.

## 5. Portal field mapping

| Portal field | What to paste |
|---|---|
| Deployed Assignment Link | Actual public `https://...streamlit.app` URL from the live app. Never use localhost. |
| Assignment Submission Git Repo Link | Private GitHub repository URL. Confirm the FlytBase collaborator has access. |
| Assignment Submission Documentation Link | `https://aeroguard-drone-security-analyst.streamlit.app/app/static/AEROGUARD_Technical_Report.pdf`, after public/incognito verification; Google Drive Anyone/Viewer is fallback. |
| Assignment Submission Demo Video Link | Viewable recording URL after the voiceover recording is complete. |

## 6. Final correctness checks

- [ ] Re-run `pytest` from the final repository clone.
- [ ] Re-run `python -m aeroguard.cli demo` from a clean sample database.
- [ ] Re-run the scalability script and update `docs/scalability_results.json` if reporting a new benchmark run.
- [ ] Ensure report examples/results still match the final code and test output.
- [ ] Submit before the deadline stated in the personalized FlytBase email: Thursday, December 3, 2026, 12:15 PM IST.
- [ ] Do not share the personalized submission URL or confidential assignment PDF publicly.
