"""Strict full-match acceptance and duplicate detection, no fabricated data."""
REQUIRED=('match_context','occurrences','batting','bowling','totals','players_fielding','duplicates_split','result')
def evaluate(gates, records):
    keys=[(r.get('match_uuid'),r.get('occurrence'),r.get('player_uuid'),r.get('category')) for r in records]
    duplicate=len(keys)!=len(set(keys)) or any(None in key for key in keys)
    checks={k:bool(gates.get(k,False)) for k in REQUIRED}
    checks['duplicates_split']=checks['duplicates_split'] and not duplicate
    missing=[k for k,v in checks.items() if not v]
    return {'checks':checks,'duplicates_or_incomplete_keys':duplicate,'status':'PASS' if not missing else 'REVIEW_REQUIRED','match_accepted':not missing,'blocking_gates':missing}
