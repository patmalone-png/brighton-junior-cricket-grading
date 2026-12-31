"""No false positives: validate only where a complete structured scorecard exists."""
def validate(scorecard, deliveries):
    count = len(deliveries['events'])
    return {'delivery_rows_found': count,
            'scorecard_rows_found': scorecard['table_row_count'],
            'scorecard_reconciliation': 'NOT_TESTED',
            'reason': 'Player innings, extras and dismissal types are not yet reliably structured from the actual Play Cricket DOM.',
            'passed': False,
            'next_step': 'Inspect actual page DOM locally, implement selectors, then reconcile team and player totals.'}
