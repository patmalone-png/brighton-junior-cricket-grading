from bowling_v57 import compare
from batting_v58 import batting_compare
rows=[{'label':f'0.{i+1}','text':'B Bowler to A Batter : No Run'} for i in range(6)]
tables=[[['Bat','Out','R','B'],['A Batter','not out','0','6']],[['Bowling','Player','O','M','R','W','Econ','Wd','NB'],['B Bowler','','1.0','1','0','0','0.0','0','0']]]
assert batting_compare([rows],tables)['balls_reconciled']
assert compare([list(reversed(rows))],tables)['comparisons'][0]['differences']['runs_conceded']==0
print('V5.8 offline integrated tests passed')
