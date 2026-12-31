from bowling_v53 import parse,compare
assert parse('B Bowler to A Batter : 2wd')[1]['runs']==2
assert parse('B Bowler to A Batter : 1 run, 1nb')[1]['runs']==2
assert parse('B Bowler to A Batter : 1b')[1]['runs']==0
assert parse('Out! Run Out. B Bowler to A Batter : A Batter dismissed')[1]['wickets']==0
assert parse('Out! Caught. B Bowler to A Batter : A Batter dismissed')[1]['wickets']==1
r=compare(['B Bowler to A Batter : No Run']*6+['B Bowler to A Batter : 1nb'],[])
assert r['calculated'][0]['calculated_overs']=='1.0' and r['calculated'][0]['attempts']==7
print('V5.3 six synthetic bowling tests passed')
