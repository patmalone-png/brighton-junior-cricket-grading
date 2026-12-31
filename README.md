# Brighton Junior Cricket Version 4.7

First provisional **actual numeric batting-run comparison** against published Play Cricket scorecard rows. Unlike earlier versions, this produces calculated-versus-published values and differences when a unique initial/surname match exists and no runs are unknown.

## Install
1. Upload `reconcile_v47.py` and `test_v47.py` to your existing repository root.
2. Keep your existing `requirements.txt` with Playwright.
3. Create `.github/workflows/reconcile-v47.yml` using Add file > Create new file and paste the supplied workflow.
4. Commit to `main`.
5. In Actions, run **Play Cricket V4.7 player numerical comparison**.
6. Download `playcricket-v47-report` and share `v47_report.json`.

## Important safeguards
- Player matching uses unique initial/surname combinations only. This is provisional, not a verified player ID.
- Any unknown delivery runs produce a `null` difference, not a fabricated zero.
- Published player names and raw descriptions are not exported to public GitHub artifacts.
- This version compares batting runs only. Balls faced, bowling figures, innings segmentation and verified identities remain to be implemented.
- `match_accepted` is always false until complete reconciliation is demonstrated.
