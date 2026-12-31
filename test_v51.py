from balls_v51 import ball,compare
assert ball('B Bowler to A Batter : 1wd')[1]==0
assert ball('B Bowler to A Batter : 1nb')[1]==1
assert ball('B Bowler to A Batter : 1 run, 1nb')[1]==1
assert ball('B Bowler to A Batter : 1lb')[1]==1
assert ball('Out! Run Out. B Bowler to A Batter : A Batter dismissed')[1]==1
rows=[['A Batter','not out','1','4']]
balls=['B Bowler to A Batter : 1wd','B Bowler to A Batter : 1nb','B Bowler to A Batter : 1 run','B Bowler to A Batter : No Run','B Bowler to A Batter : 1lb']
assert compare(balls,rows)['exact']==1
print('V5.1 six synthetic checks passed')
