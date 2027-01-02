import json
from dismissal_continuity_v58 import audit
r=json.load(open('v58_report 4.json'))
a=audit(r)
assert len(a['players'])==22
assert not a['verified'] and not a['season_aggregation_eligible']
assert all(p['season_innings_count'] is None for p in a['players'])
print('Dismissal continuity audit passed:',len(a['players']))
