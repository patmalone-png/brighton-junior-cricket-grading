# Brighton Junior Cricket | PlayHQ extraction proof of concept

This is a **diagnostic prototype**, not a completed player-statistics scraper. It tests whether a Chromium browser can render a public PlayHQ Game Centre page, click Scorecard and Line-up, and capture rendered text and HTML table rows. It intentionally does not guess player identities or invent batting/bowling statistics.

## Install and run

Install Python 3.10+ first. In this directory run:

```bash
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m streamlit run app.py
```

On Linux you may also need OS dependencies: `python -m playwright install --with-deps chromium`.

The app opens locally in your browser. Paste a public PlayHQ **Game Centre** URL and click **Test extraction**. A Brighton/SECA 2026/27 match URL is pre-filled.

## What to check

- HTTP status and final URL: did the browser load the requested match?
- Rendered Scorecard and Line-up text: are names and batting/bowling numbers present?
- Extracted HTML table rows: did simple structured extraction work?
- Download the diagnostic JSON and inspect it locally if the tables are empty.

If the page renders data in divs instead of tables, the next iteration will require selectors based on the actual captured DOM. This prototype **does not yet** parse individual batting/bowling columns or discover a full season of matches. A positive test establishes feasibility, not extraction completeness.

## Privacy and permissions

Only public pages are accessed. No login, access-control bypass, hidden profiles or private APIs. Respect PlayHQ terms and reasonable request limits. Keep all output containing junior players' names private; avoid committing it to GitHub. Obtain appropriate club approval before processing player records.

## GitHub

Create a **private** repository and upload `app.py`, `extractor.py`, `requirements.txt`, `README.md`, and `.gitignore`. Run locally first. GitHub Pages alone cannot run this Python/Chromium backend.

## Run entirely on GitHub (no local Python required)

1. Create a **private** GitHub repository, with no README auto-generated.
2. Upload the **contents** of this folder to the repository root, keeping `.github/workflows/extract.yml` in its exact nested path. GitHub's web upload may not preserve hidden folders reliably; if necessary create `.github/workflows/extract.yml` through **Add file → Create new file** and paste its contents.
3. Open **Actions → Test PlayHQ match extraction → Run workflow**.
4. Keep or replace the pre-filled public Game Centre URL and run it.
5. When the job finishes, open the run and download the `playhq-extraction-diagnostic` artifact from **Artifacts**.
6. Unzip it and inspect `summary.txt` and `diagnostic.json`. Do not publish files containing junior players' names.

This GitHub Actions workflow runs Chromium on GitHub-hosted Linux and downloads results as a private workflow artifact. It **does not host a live Streamlit website**. `app.py` remains available for optional local use. A persistent interactive website would require a separate Python hosting service.

GitHub-hosted runs may fail if PlayHQ blocks automated requests, changes its layout, or requires data not publicly available. Such a failure is useful diagnostic evidence, not proof that a private API key is needed.
