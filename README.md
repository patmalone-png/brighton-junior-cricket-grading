# Brighton Play Cricket V4.8

Implements the user-confirmed Play Cricket convention: a run-out with no runs stated is a legal dot ball; explicit runs on a run-out are credited to the striker. Also interprets the duck icon as zero in batting scorecards.

Install into your existing GitHub repository:
1. Upload `reconcile_v48.py` and `test_v48.py` to the root.
2. Keep existing `requirements.txt` with Playwright.
3. Create `.github/workflows/reconcile-v48.yml` and paste the supplied workflow.
4. Commit to `main`.
5. In Actions run **Play Cricket V4.8 batting reconciliation**.
6. Download `playcricket-v48-report` and inspect `v48_report.json`.

This is a provisional batting-runs comparison, not full match acceptance. Name matching uses initial and surname; innings, balls faced, bowling figures and stable player IDs remain unverified. Public reports exclude names. The zero-run run-out rule applies only when no wide, no-ball or other scoring is stated.
