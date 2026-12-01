# Changelog

## 1.2.2 - Download-only technical report

- Simplified the dashboard documentation panel to one reliable **Download technical report (PDF)** control.
- Removed the in-app shareable-PDF link and the copyable portal Documentation Link display, avoiding the problematic Streamlit static-file route.
- Confirmed the download button sends the PDF bytes from `reports/AEROGUARD_Technical_Report.pdf` to the browser as a downloadable PDF.
- Clarified that the separate portal Documentation Link must be created by uploading the downloaded report to a file-sharing service with evaluator viewer access (for example, Google Drive Anyone with the link — Viewer).
- Added regression tests for the download-only UI and PDF asset.

## 1.2.1 - PDF link routing and layout safety

- Replaced the relative Markdown PDF hyperlink with an absolute `st.link_button` target.
- Added a visible copyable URL for the documentation field in the submission portal.
- Added `AEROGUARD_PUBLIC_APP_URL` override support through environment variables or Streamlit Secrets.
- Kept the PDF in `reports/` and `static/` byte-for-byte identical; report generation now refreshes both locations.
- Added regression tests ensuring public static URLs use `/app/static/` at the origin root and never include `/~/+/`.
- Increased top safe-area spacing below the Streamlit Cloud toolbar and added overflow/box-sizing safeguards to reduce clipped panel edges.
- Updated deployment, QA, README and report documentation.

## 1.2.0

- Added visual gallery and selected-frame previews for synthetic illustrative display assets.
- Added polished dark UI, context-aware analyst Q&A and complete technical documentation.
