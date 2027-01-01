"""One source record for explicit scorecard duck evidence; no blank-to-zero guesses."""
def resolve(score_cells, comparison):
    cells=score_cells or []
    raw=str(cells[2]).strip().lower() if len(cells)>2 else ''
    explicit=('🦆' in raw or raw=='duck')
    runs=comparison.get('published_runs')
    if runs is None and explicit:
        runs=0
    return {'published_runs':runs,'duck_evidence':explicit,'source':'scorecard_runs_cell' if explicit else 'published_numeric_or_unresolved'}
