# Upload AEROGUARD v1.2.1 to the existing GitHub repository

This release fixes the shareable PDF link and increases the top safe-area spacing to keep the first dashboard panel clear of Streamlit Community Cloud's floating toolbar.

## 1. Replace the project files

1. Download and extract `AEROGUARD_Final_Release_v1.2.1_PDF_Link_Fix.zip`.
2. Open the extracted `AEROGUARD/` folder.
3. Open the existing private repository: `https://github.com/Shashank0316/aeroguard-drone-security-analyst`.
4. Select **Add file → Upload files**.
5. Upload all files and folders inside `AEROGUARD/` to the repository root. Allow GitHub to replace files with matching paths and add new files.
6. Confirm these paths exist at the repository root:
   - `dashboard.py`
   - `.streamlit/config.toml`
   - `src/aeroguard/public_urls.py`
   - `tests/test_public_urls.py`
   - `static/AEROGUARD_Technical_Report.pdf`
   - `reports/AEROGUARD_Technical_Report.pdf`
7. Commit with: `Fix absolute PDF link and Streamlit layout safe area`.

Do not upload `.env`, API keys, local `.db` files, caches or the original confidential assignment PDF. Keep the repository private and retain `assignments@flytbase.com` as a collaborator.

## 2. Wait for the hosted app to redeploy

1. Open the AEROGUARD app's **Manage app** panel.
2. Confirm the new deployment completes without an error.
3. Hard-refresh the app with `Ctrl + Shift + R`.
4. Run/reset the sample session if the dashboard has no data.
5. Check that the hero panel starts below the floating top toolbar and its rounded top border is fully visible.

## 3. Verify the corrected PDF action

1. Scroll to **Technical report & design notes**.
2. Click **Open shareable PDF report**. It must open a new browser tab.
3. The dashboard also prints the exact URL in a code block. It should be:

   `https://aeroguard-drone-security-analyst.streamlit.app/app/static/AEROGUARD_Technical_Report.pdf`

4. The address must not contain `/~/+/`.
5. Open the same URL in a signed-out/incognito browser window. Confirm the browser displays the PDF rather than the app shell or a sign-in page.

Streamlit static files are served from `./static/` at `/app/static/[filename]` when `server.enableStaticServing = true`. A public app is required for an evaluator to access it without signing in.

## 4. If the app subdomain changes

Set this in Streamlit **Manage app → Settings → Secrets**:

```toml
AEROGUARD_PUBLIC_APP_URL = "https://your-current-app-subdomain.streamlit.app"
```

The dashboard reads that setting when it constructs the absolute PDF URL. Update `PUBLIC_APP_URL` in `scripts/generate_report.py` and regenerate the report if the subdomain changes, so the PDF and dashboard show the same link.
