# Upload AEROGUARD v1.2.2 — download-only PDF panel

This release removes the in-app “Open shareable PDF report” control and the displayed portal URL. The **Download technical report (PDF)** button remains and downloads the PDF to the viewer's device using Streamlit's native download mechanism.

## Update the existing private GitHub repository

1. Download and extract `AEROGUARD_Final_Release_v1.2.2_Download_Only.zip`.
2. Open the extracted `AEROGUARD/` folder.
3. Open `https://github.com/Shashank0316/aeroguard-drone-security-analyst`.
4. Select **Add file → Upload files**.
5. Upload all contents inside the extracted folder to the repository root, replacing files with matching paths.
6. Commit with: `Simplify PDF documentation panel to download-only`.
7. Keep the repository private and retain `assignments@flytbase.com` as a collaborator.

## Verify the deployment

1. Wait for Streamlit Community Cloud to finish redeploying the new commit.
2. Hard-refresh the app with `Ctrl + Shift + R`.
3. Click **Run / reset sample session** if sample data is empty.
4. Scroll to **Technical report & design notes**.
5. Click **Download technical report (PDF)**. The browser should download `AEROGUARD_Technical_Report.pdf`. Open the downloaded file locally to confirm that it is valid.
6. Confirm the in-app shareable-PDF link and portal URL display are gone.

## Provide the separate Documentation Link in the FlytBase portal

The dashboard download button is a file download, not a shareable web URL. Upload the downloaded PDF to Google Drive or another approved file-sharing service. Set General access to **Anyone with the link — Viewer**, copy the resulting share URL, and verify it in an incognito browser before entering it in the portal.

Do not use a `file:///` path, localhost URL, or private GitHub blob URL.


## Optional cleanup of files from the previous PDF-link experiment

The new dashboard no longer uses a static PDF route. After uploading the new files, you may delete these obsolete tracked items from GitHub if they remain:

- `static/AEROGUARD_Technical_Report.pdf` (and the now-unused `static/` folder)
- `src/aeroguard/public_urls.py`
- `tests/test_public_urls.py`

The updated `.streamlit/config.toml` no longer enables static file serving. Leaving old unreferenced files in the private repository will not prevent the dashboard from running, but deleting them keeps the repository tidy.
