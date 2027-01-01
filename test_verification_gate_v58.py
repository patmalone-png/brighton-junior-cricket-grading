from verification_gate_v58 import assess
r={'fielding_attribution':{'innings':[{'complete':True,'unresolved_events':[],'fielders':[{'status':'VERIFIED'}]} for _ in range(4)]},'player_performance_matching':{'innings':[{'rows_detail':[{'role':'batter','statistics_verified':True} for _ in range(28)]+[{'role':'bowler','statistics_verified':True} for _ in range(37)]}]}}
a=assess(r)
assert a['fielding_verified'] and a['baseline_65_preserved'] and a['fielding_verified_records']==4
assert not a['match_accepted'] and not a['match_result_verified']
print('Gate tests passed')
