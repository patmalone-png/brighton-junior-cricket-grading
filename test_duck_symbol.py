from batting_v58 import batting_compare
sections=[[{'text':'Bowler to Batter: no run'}]]
tables=[[['Name','How out','Runs','Balls'],['Batter','run out','🦆','1']]]
r=batting_compare(sections,tables)
assert r['runs_reconciled'] and r['balls_reconciled'],r
print('duck symbol passed')
