"""Conservative match/innings/playing-period evidence model."""
import re

def detect(text, innings_labels=None, format_hint=None):
    labels=innings_labels or []
    fmt=(format_hint or '').lower()
    one_day=bool(re.search(r'\bone.day\b|\b1.day\b',fmt))
    two_day=bool(re.search(r'\btwo.day\b|\b2.day\b',fmt))
    split=bool(re.search(r'\bsplit innings\b',fmt))
    return {'format':'ONE_DAY' if one_day and not two_day else 'TWO_DAY' if two_day and not one_day else 'UNKNOWN',
            'split_innings_indicated':split,'visible_innings_count':len(labels),
            'innings_labels_present':bool(labels),'statistical_innings_ids_verified':False,
            'playing_period_links_verified':False,'batting_team_verified':False,
            'bowling_team_verified':False,'innings_number_verified':False,
            'match_structure_gate':False,
            'reason':'Innings selector, team associations and continuation relationships require independent source mapping.'}
