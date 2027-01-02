from universal_batting_status_v58 import classify,audit
assert classify(0,6,'not out')=='ZERO_NOT_OUT'
assert classify(0,6,'b: Smith')=='DUCK'
assert classify(30,40,'retired not out')=='RETIRED_NOT_OUT'
assert classify(0,0,'did not bat')=='DID_NOT_BAT'
assert classify(3,9,'')=='UNRESOLVED'
assert not audit({})['season_aggregation_eligible']
print('Universal status tests passed')
