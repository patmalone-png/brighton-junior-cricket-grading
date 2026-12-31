from bowling_v57 import compare
rows=[{'label':f'17.{min(i+1,6)}','text':f'B Bowler to A Batter : {v}'} for i,v in enumerate(['No Run']*4+['1nb']*3+['No Run'])]
tables=[[['Bat']], [['Bowling','Player','O','M','R','W','Econ','Wd','NB'],['B Bowler','','1.0','0','3','0','3.00','0','3']]]
r=compare([list(reversed(rows))],tables)['comparisons'][0]
assert r['credited']==6 and r['genuine_legal']==5
assert r['calculated']['runs_conceded']==3 and r['calculated']['batted_runs']==0
assert r['differences']['runs_conceded']==0
print('V5.7.4 tests passed')
