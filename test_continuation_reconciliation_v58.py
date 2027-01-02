from continuation_reconciliation_v58 import reconcile
r={'source_scoring_exception':{'source_evidence_consistent':True},'team_innings_association':{'verified':True,'innings':[{'team':'A','runs':96,'wickets':3},{'team':'B','runs':82,'wickets':5},{'team':'B','runs':83,'wickets':5},{'team':'A','runs':77,'wickets':5}]},'player_performance_matching':{'innings':[{'rows_detail':[]} for _ in range(4)]},'batting_uuid_trace':{'innings':[{'batting_trace':[]} for _ in range(4)]}}
a=reconcile(r)
assert not a['verified'] and not a['season_aggregation_eligible']
assert sorted(x['runs'] for x in a['teams'])==[165,173]
print('Continuation tests passed')
