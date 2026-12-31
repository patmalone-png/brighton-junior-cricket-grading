from batting_v58 import batting_compare
rows=[{'label':'0.1','text':'B Bowler to A Batter : 7 runs'}]
tables=[[['Name','Out','R','B'],['A Batter','not out','7*','1']]]
assert batting_compare([rows],tables)['runs_reconciled']
tables[0][1][2]=''
assert batting_compare([rows],tables)['comparisons'][0]['published_runs'] is None
tables[0][1][2]='🦆'
assert batting_compare([rows],tables)['comparisons'][0]['published_runs']==0
tables[0][1][2]=''
assert batting_compare([rows],tables,{('a','batter')})['comparisons'][0]['published_runs']==0
print('V5.8.1 formatting regressions passed')
