# Deploy AEROGUARD on Streamlit Community Cloud

This is the recommended hosting path for the Streamlit dashboard. The deployed app URL (for example, `https://your-app-name.streamlit.app`) is the **Deployed Assignment Link**. Do not submit `http://localhost:8501`; localhost is only reachable from the computer running the app.

## Before deploying

1. Push the complete `AEROGUARD/` project folder to your private GitHub repository.
2. Keep the repository private, as requested in the FlytBase assignment.
3. Add `assignments@flytbase.com` as a collaborator with repository access, as requested in the assignment.
4. Ensure `requirements.txt`, `pyproject.toml`, `dashboard.py`, and `src/aeroguard/` are in the repository root/project structure exactly as provided.

`requirements.txt` begins with `-e .` so Streamlit Community Cloud installs the local AEROGUARD package as well as its dependencies.

## Create the hosted app

1. Open https://share.streamlit.io/ and sign in with GitHub.
2. In Streamlit Community Cloud, connect GitHub access to the private repository. In Streamlit account settings, open **Linked accounts** and authorize access to private repositories if prompted.
3. Choose **Create app**.
4. Select the AEROGUARD private repository and the branch you pushed.
5. Set **Main file path** to `dashboard.py`.
6. In **Advanced settings**, choose Python 3.11 or another version supported by the selected dependencies (3.11 is the recommended initial choice).
7. Deploy the app and wait for the build to finish.

Official instructions:
- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
- https://docs.streamlit.io/deploy/streamlit-community-cloud/get-started/connect-your-github-account

## Validate before submitting

1. Open the generated `https://...streamlit.app` link in a private/incognito browser window where you are not signed in to Streamlit.
2. Confirm the dashboard loads without asking the viewer to log in.
3. Click **Run / reset sample surveillance session**.
4. Confirm frame, event and alert counts appear.
5. Test the frame search and analyst Q&A controls.
6. Copy the final public app URL into **Deployed Assignment Link**.

## Important limitations

- The Streamlit app uses SQLite for this prototype. Hosted app storage may be reset when the app restarts or is redeployed; this is acceptable for the reproducible sample assignment demo, but it is not durable production storage.
- The hosted deterministic simulation does not require an API key. Do not add private API keys to the repository. Use Streamlit **Secrets** for any credentials needed by an optional remote VLM or agent service.
- The optional local Ollama endpoint at `localhost:11434` on your PC will not be reachable from the hosted Streamlit service. The hosted dashboard should be demonstrated in deterministic simulated mode unless a separately hosted VLM endpoint is configured.
- Keep the GitHub repository private. Streamlit Community Cloud can be authorized for private-repository access; the deployed app link itself can be shared with the evaluator.
