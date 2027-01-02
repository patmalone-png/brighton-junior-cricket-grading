from scoring_error_exception_v58 import apply,MATCH_ID
def associate(labels):
 return {"verified":True,"innings":[{"team":"McKinnon U12 1","runs":96,"wickets":3},{"team":"Brighton U12 2","runs":82,"wickets":5},{"team":"Brighton U12 2","runs":83,"wickets":5},{"team":"McKinnon U12 1","runs":77,"wickets":5}]}
r={'team_innings_association':associate(['1st MCK 3-96','1st BRI 5-82','2nd BRI 5-83','2nd MCK 5-77']),'match_accepted':False}
assert apply(r,MATCH_ID)['source_scoring_exception']['source_evidence_consistent']
assert not r['match_accepted']
assert 'source_scoring_exception' not in apply({},'different')
print('Exception tests passed')
