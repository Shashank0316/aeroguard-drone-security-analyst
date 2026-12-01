# Deploy AEROGUARD on Streamlit Community Cloud

This guide describes the deployment path used for the FlytBase evaluation prototype. The GitHub repository remains private; the Streamlit application has its own separate viewer-sharing setting.

## A. Prepare the private repository

1. Create or use the private repository `Shashank0316/aeroguard-drone-security-analyst`.
2. Upload the **contents** of the `AEROGUARD/` project folder to the repository root. `dashboard.py`, `requirements.txt`, `pyproject.toml`, `.streamlit/`, `src/`, `assets/`, `docs/` and `reports/` must be at the expected paths.
3. Confirm `requirements.txt` includes `-e .` so Community Cloud installs the local `aeroguard` package.
4. Do not upload `.env`, API keys, local SQLite databases, Python caches or the confidential FlytBase assignment PDF.
5. In GitHub, open **Settings → Collaborators**, invite `assignments@flytbase.com`, and confirm the invitation/access.
6. Keep the repository **Private**, as requested by the assignment.

## B. Connect Streamlit to GitHub

1. Open [Streamlit Community Cloud](https://share.streamlit.io/) and sign in using the GitHub account that owns the repository.
2. In the Streamlit account settings, open Linked accounts / Source control and connect GitHub.
3. Authorize Streamlit to access the private repository. If the repository is not listed, revisit the GitHub authorization and grant access to the selected private repository or all repositories as appropriate.
4. Return to the workspace.

## C. Create the app

1. Select **Create app**.
2. Choose the GitHub deployment option (for the UI used during this project: **Deploy a public app from GitHub → Deploy now**).
3. If prompted whether an app already exists, choose **Yup, I have an app**.
4. Enter:

   | Field | Value |
   |---|---|
   | Repository | `Shashank0316/aeroguard-drone-security-analyst` |
   | Branch | `main` |
   | Main file path | `dashboard.py` |
   | App URL | `aeroguard-drone-security-analyst` if the subdomain remains available |

5. Open **Advanced settings** and select **Python 3.11**.
6. Leave Secrets empty for deterministic demo mode. Never enter example placeholder secrets or commit real credentials.
7. If you change the Streamlit custom subdomain from the configured default, add `AEROGUARD_PUBLIC_APP_URL = "https://your-new-subdomain.streamlit.app"` under Streamlit **Manage app → Settings → Secrets**. The dashboard reads this override when constructing the PDF link.
8. Save advanced settings and select **Deploy**.

## D. Validate the first launch

1. Wait for dependency installation and the app process to finish. If launch fails, open **Manage app** and inspect the Community Cloud logs.
2. Confirm the AEROGUARD header and operations sidebar appear.
3. Select **Run / reset sample session**. The dashboard should display 12 indexed frames, 12 events and 6 alerts.
4. Confirm the visual gallery loads all 12 bundled stills and clearly identifies them as synthetic illustrative assets.
5. Search `Ford F150`; confirm frames `ag-demo-001`, `ag-demo-002` and `ag-demo-003` appear.
6. Test the analyst with: `What vehicles were seen today? Were there any after-hours security alerts? Explain the suspicious activity using the indexed frame evidence.`
7. Confirm the answer contains vehicle observations and alert details/evidence. The default mode is deterministic retrieval; do not enable the LangChain option unless a reachable chat-model endpoint is configured.
8. Open the report download control and verify the PDF downloads.

## E. Make the deployed application viewable by the evaluator

The repository and deployed app have separate visibility controls. Keep the **GitHub repository private**. In the Streamlit app:

1. Open **Share** or **Manage app → Settings**.
2. Open **Sharing** / **Who can view this app**.
3. Select the public app option if the personalized submission portal requires an anyone-with-the-link URL.
4. Save the setting and copy the app URL from Share.
5. Open that URL in an incognito/private browser window where you are not signed in. Confirm the application loads and the reviewer can run the sample session.

If public sharing is not permitted by the workspace, keep the app private and invite the named evaluator as a Streamlit viewer. However, that may not satisfy a portal's generic “anyone with the link can view” validator; ask FlytBase before changing repository visibility.

## F. Update and redeploy after a code change

1. Upload/commit the new project files to the `main` branch.
2. Community Cloud detects the commit and starts a new deployment.
3. Open **Manage app** and wait until the new deployment is healthy.
4. Hard refresh the page, then click **Run / reset sample session** to rebuild sample records with the current code.
5. Re-run the frame search and analyst test.

Do not delete and recreate the app for ordinary code updates. Python version changes are different: Streamlit's documented workflow requires deleting and redeploying to change the Python version. Avoid changing it after initial deployment unless needed.

## G. Final links for the FlytBase portal

- **Deployed Assignment Link:** the actual public `https://...streamlit.app` URL copied from the live app. Never use `localhost`.
- **Git Repository Link:** `https://github.com/Shashank0316/aeroguard-drone-security-analyst` (keep private; confirm the FlytBase collaborator invitation is accepted/access works).
- **Documentation Link (preferred):** `https://aeroguard-drone-security-analyst.streamlit.app/app/static/AEROGUARD_Technical_Report.pdf`. Static serving is enabled in `.streamlit/config.toml`, and the report is committed at `static/AEROGUARD_Technical_Report.pdf`. The dashboard uses `st.link_button` with this absolute URL; do not use a relative Markdown link because Community Cloud can resolve it beneath its internal `/~/+/` route. Do not submit a URL containing `/~/+/`. Open the exact URL in an incognito browser and confirm the PDF loads before pasting it into the portal. If the app subdomain changes, set `AEROGUARD_PUBLIC_APP_URL` and update the URL in the report.
- **Documentation Link (fallback):** upload `reports/AEROGUARD_Technical_Report.pdf` to Google Drive, set General access to **Anyone with the link — Viewer**, and paste the resulting share URL only if the verified absolute static route is unavailable.
- **Demo Video Link:** add after recording the screen capture(s) with your own voiceover and enabling viewer access.

## H. Operational caveats

- Community Cloud's local filesystem is not durable storage. The SQLite database is appropriate for this reproducible assessment demo, not as a production evidence-retention store.
- The default hosted path is deterministic simulation. A local Ollama endpoint on the candidate's PC cannot be reached from the cloud application; hosted VLM/LLM mode requires a separately reachable secured service and Streamlit Secrets.
- The 12 synthetic images are display assets only and are not VLM inputs. Use a permitted real video/image dataset and the separate `image_path` processing route for actual visual-model evaluation.

## Official Streamlit references

- [Deploy an app on Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)
- [Share your app](https://docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app)
- [App settings](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app/app-settings)
- [Static file serving](https://docs.streamlit.io/develop/concepts/configuration/serving-static-files)
- [File organization](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization)
