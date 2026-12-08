# Deployment guide (free hosting) - NOT YET DEPLOYED
No hosted instance exists yet. Deployment needs your own hosting account login, which could not be performed from the build environment. Everything below has been verified locally in the public-demonstration configuration (`docs/public_mode_results.md`).

## Streamlit Community Cloud (free, no card)
1. Push this repository to GitHub (see `README.md`).
2. Sign in at https://share.streamlit.io with GitHub -> *Create app* -> *Deploy a public app from GitHub*.
3. Repository: `ThabeloT/labflow-ai-engineering-laboratory-assistant`, branch `main`, main file `app.py`. In *Advanced settings* choose Python 3.12.
4. Under *Secrets* add exactly: `LABFLOW_PUBLIC_DEMO = "1"`. **Do not add `OPENAI_API_KEY`.**
5. Deploy. Afterwards check: the yellow "Public demonstration" banner appears; Data Import shows no upload widgets; "Load bundled sample workbook" gives 5 equipment, 6 requests, 0 overdue on the dashboard; a troubleshooting report for LF-2026-001 generates, verifies, can be approved by entering a reviewer ID, and exports to PDF.

## What public-demonstration mode does
Shows a disclosure banner; disables file uploads (only the bundled fictional files can be loaded); keeps live OpenAI off even if a key is present; uses fictional data only.

## Disclosures that apply to any hosted copy
- Live OpenAI integration is **untested and not enabled**; reports are labelled Demonstration.
- **No authentication.** All visitors share one dataset, one set of reports and one audit trail; anyone can approve a report by typing a reviewer ID.
- **Storage is temporary.** SQLite and files live on the host's ephemeral disk and reset on restart or redeploy; they are unencrypted.
- Free-tier apps may sleep when idle. No paid service is required.
- Not production security; no compliance claims.

## Local run in the same mode
    LABFLOW_PUBLIC_DEMO=1 streamlit run app.py
