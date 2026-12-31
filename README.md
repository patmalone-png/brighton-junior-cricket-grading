# Brighton Play Cricket Version 5.0

Integrates row-aware duck SVG recognition into provisional batting-run reconciliation. A blank runs cell containing SVG is interpreted as zero only if the player batted. Empty did-not-bat cells remain unknown. This match-specific SVG heuristic is provisional until the icon's actual identity is verified.

## Installation
1. Upload `reconcile_v50.py` and `test_v50.py` to your existing repository root.
2. Keep existing `requirements.txt` with Playwright.
3. Create `.github/workflows/reconcile-v50.yml` and paste the supplied workflow.
4. Commit to `main`.
5. In Actions run **Play Cricket V5.0 batting reconciliation**.
6. Download `playcricket-v50-report` and share `v50_report.json`.

The report shows anonymised calculated-versus-published batting-run comparisons. Initial/surname matches remain provisional. Balls faced, bowling, innings boundaries, player IDs and full match acceptance are not yet verified.
