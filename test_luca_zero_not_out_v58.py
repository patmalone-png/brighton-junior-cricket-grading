import json
from luca_zero_not_out_v58 import apply,MATCH_ID
r=json.load(open('v58_report 5.json'))
a=apply(r,MATCH_ID)
assert a['luca_status_correction']['applied']
assert a['luca_status_correction']['combined_balls']==15
assert not a['luca_status_correction']['season_aggregation_eligible']
assert 'luca_status_correction' not in apply({},'other')
print('Luca correction tests passed')
