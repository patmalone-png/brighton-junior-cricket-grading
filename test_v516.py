from acceptance_v516 import summary,dismissals,gates
r=summary([{'cells':['Extras','12 wides 14 no balls 1 leg bye 7 byes 34'],'links':[]},{'cells':['Total','20 overs 4 wickets 80 minutes 96'],'links':[]}])
assert r['published_extras']==34 and r['published_total']==96
c={'calculated_innings_total':96,'wides':12,'no_balls':14,'byes':7,'leg_byes':1,'bowler_wickets':1}
a=gates(c,r,{'unparsed':0,'bowler_credited':1,'total':4},True,True)
assert a['status']=='REVIEW_REQUIRED' and not a['match_accepted']
print('V5.16 fail-closed acceptance passed')
