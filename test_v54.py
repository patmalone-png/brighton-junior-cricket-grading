from integrity_v54 import analyse
items=[('19.1','No Run'),('19.2','No Run'),('19.3','1 run'),('19.4','No Run'),('19.5','1nb'),('19.5','No Run'),('19.6','1wd'),('19.6','1 run')]
s=[{'index':0,'rows':[{'label':label,'text':f'T Bowler to A Batter : {outcome}'} for label,outcome in items]}]
r=analyse(s)
assert r['legal_deliveries']==6 and r['attempts']==8 and not r['problem_overs'],r
print('V5.4 final-over fixture passed')
