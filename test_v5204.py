from match_acceptance_v5204 import evaluate,REQUIRED
assert evaluate({k:True for k in REQUIRED},[])['match_accepted']
r={'match_uuid':'m','occurrence':1,'player_uuid':'p','category':'batting'}
assert not evaluate({k:True for k in REQUIRED},[r,r])['match_accepted']
assert not evaluate({},[])['match_accepted']
print('V5.20.4 gates passed')
