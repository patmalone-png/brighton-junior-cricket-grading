"""Evidence-first batting-status audit. Does not mutate source or approve aggregation."""
import re
from seca_rules_2026_27 import RULES

def classify(runs, balls, description):
    d=' '.join(str(description or '').lower().split())
    if 'did not bat' in d:return 'DID_NOT_BAT'
    if 'retired hurt' in d:return 'RETIRED_HURT'
    if 'retired not out' in d:return 'RETIRED_NOT_OUT'
    if 'retired out' in d:return 'RETIRED_OUT'
    if re.search(r'\bnot out\b',d):return 'ZERO_NOT_OUT' if runs==0 else 'NOT_OUT'
    if re.search(r'(?<![a-z])(?:caught|c:|bowled|b:|lbw|stumped|run out|hit wicket)(?![a-z])',d):return 'DUCK' if runs==0 else 'DISMISSED'
    return 'UNRESOLVED'

def audit(report):
    # Existing report lacks independently linked dismissal text: never guess.
    return {'rules':RULES,'verified':False,'season_aggregation_eligible':False,'status':'REVIEW_REQUIRED','reason':'Player-linked published dismissal descriptions and retirement return order not yet extracted','luca_evidence_preserved':report.get('luca_status_correction',{}).get('applied',False)}
