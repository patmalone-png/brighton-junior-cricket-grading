from bowling_v57 import compare
rows=[{'label':f'17.{min(i+1,5)}','text':f'B Bowler to A Batter : {v}'} for i,v in enumerate(['No Run']*4+['1nb']*3+['No Run'])]
score=[[['Bat','R']], [['Bowler','O','R','W','WD','NB'],['B Bowler','1.0','3','0','0','3']]]
r=compare([list(reversed(rows))],score)
c=r['comparisons'][0]
assert c['credited']==6 and c['genuine_legal']==5 and c['attempts']==8
assert c['differences']['overs']==0 and c['differences']['runs']==0
print('V5.7 synthetic bowling reconciliation passed')
