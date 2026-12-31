# Brighton Junior Cricket - Version 4.4 staged validation

This is a GitHub-ready **diagnostic** for player attribution and scorecard reconciliation. It is not a validated player-statistics database.

## Install into your existing repository

1. Upload `pipeline_v44.py` and `test_pipeline_v44.py` to the repository root.
2. Keep the existing `requirements.txt`; Playwright is already included.
3. Create `.github/workflows/extract-v44.yml` via **Add file > Create new file** and paste the supplied workflow file.
4. Commit to `main`.
5. In **Actions**, run **Play Cricket V4.4 staged player validation**.
6. Choose stage **A first**. Review its report before running B and then C.
7. Download `playcricket-v44-stage-report` and inspect `v44_stage_A.json`, `v44_stage_B.json`, or `v44_stage_C.json`.

## Stages

- **A: Player attribution.** Identify bowler, striker and dismissed player from each delivery and count matching player-pair rows. Distinct name strings are counted, but stable player IDs and innings identity remain unverified.
- **B: Scorecard structure.** Inspect scorecard table headings and row counts to prepare for accurate column mapping. No player details are exported.
- **C: Provisional reconciliation.** Calculate known batter runs for attributable events, flag unknown scoring, and report outstanding reconciliation prerequisites. A match is never marked reconciled until verified innings, player identities, all scoring and scorecard totals agree.

## Key regression cases

- 9.1: striker scores 1 while non-striker is run out.
- 1.6: striker run out; cumulative batting summary is not delivery runs.
- 6.2: caught dismissal; bowler wicket credit.

## Privacy

All public GitHub artifacts contain counts, flags and column headings only. No junior player names or raw ball-by-ball descriptions are uploaded. The parser uses public page text transiently in memory.
