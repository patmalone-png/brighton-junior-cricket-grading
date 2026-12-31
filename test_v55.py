from integrity_v55 import analyse
def section(ref,events):
 return {'index':ref,'rows':[{'label':f'{ref}.{min(i+1,6)}','text':f'B Bowler to A Batter : {e}'} for i,e in enumerate(events)][::-1]}
a=section(17,['No Run']*5+['1nb','1nb','1nb'])
b=section(19,['No Run']*4+['1nb','No Run','1wd','1 run'])
r=analyse([a,b]);assert r['genuine_legal']==11 and r['credited_balls']==12 and r['deemed_eighth_balls']==1,r
assert not r['problem_overs'],r
print('V5.5 eighth-ball no-ball and final-over cases passed')
