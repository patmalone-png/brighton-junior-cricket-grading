from integrity_v56 import analyse
def section(ref,events):
 return {'index':ref,'rows':[{'label':f'{ref}.{min(i+1,6)}','text':f'B Bowler to A Batter : {e}'} for i,e in enumerate(events)][::-1]}
# Eighth attempt legal, but only five genuinely legal in total.
a=section(17,['No Run']*4+['1nb']*3+['No Run'])
# Eighth attempt is a no-ball.
b=section(16,['No Run']*5+['1nb']*3)
# Final over requires six genuine legal balls.
c=section(19,['No Run']*4+['1nb','No Run','1wd','1 run'])
r=analyse([a,b,c])
assert r['genuine_legal']==16 and r['deemed_eighth_balls']==2 and r['credited_balls']==18,r
assert not r['problem_overs'],r
print('V5.6 three synthetic over-completion cases passed')
