from reconcile_v47 import compare
balls=['F Skurrie to F Wilson : 1 run','F Skurrie to F Wilson : No Run','Out! Run Out. F Skurrie to F Wilson : 1 run, I Azar dismissed']
score=[['Batting','','Runs Scored'],['F Wilson','','2'],['I Azar','','0']]
r=compare(balls,score)
assert r['players_compared']==1 and r['comparisons'][0]['difference']==0,r
assert r['match_accepted'] if 'match_accepted' in r else not r['batting_runs_fully_reconciled']
print('V4.7 synthetic numeric comparison passed')
