# Brighton Cricket Version 5.5

Implements the user-confirmed U12-U18 over-completion convention. Overs 1-19 stop at six credited balls or eight attempts. When the eighth attempt is a wide or no-ball and only five genuine legal deliveries have occurred, it is deemed credited for over completion. The event remains a genuine wide/no-ball for accuracy and extras. Over 20 requires six genuinely legal deliveries without the eight-attempt cap.

## Installation
1. Upload `integrity_v55.py` and `test_v55.py` to your existing GitHub repository root.
2. Keep existing `requirements.txt` with Playwright.
3. Create `.github/workflows/integrity-v55.yml` and paste the supplied workflow.
4. Commit to `main`.
5. In Actions run **Play Cricket V5.5 junior over completion**.
6. Download `playcricket-v55-report` and share `v55_report.json`.

The report distinguishes genuine legal balls, deemed eighth balls, credited balls and attempts. This is a competition-specific diagnostic; it does not yet reconcile bowling figures against individual scorecard rows.
