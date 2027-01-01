from stage2_integration_v58 import apply
r=apply({'match_accepted':False},['1st MCK 3-96','1st BRI 5-82','2nd BRI 5-83','2nd MCK 5-77'],'McKinnon U12 1')
assert r['team_innings_association']['verified']
assert r['split_innings_result_audit']['winner_consistent']
assert not r['split_innings_result_audit']['verified'] and not r['match_accepted']
print('Stage 2 integration tests passed')
