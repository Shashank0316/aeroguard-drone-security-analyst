# Changelog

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
