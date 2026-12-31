from balls_v52 import classify,compare
assert classify('B Bowler to A Batter : 1wd')[1:]==(0,'WIDE')
assert classify('B Bowler to A Batter : 1nb')[1:]==(0,'NO_BALL')
assert classify('B Bowler to A Batter : 1 run, 1nb')[1:]==(0,'NO_BALL')
assert classify('B Bowler to A Batter : 1lb')[1]==1
assert classify('Out! Run Out. B Bowler to A Batter : A Batter dismissed')[1]==1
rows=[['A Batter','not out','1','3']]
balls=['B Bowler to A Batter : 1wd','B Bowler to A Batter : 1nb','B Bowler to A Batter : 1 run','B Bowler to A Batter : No Run','B Bowler to A Batter : 1lb']
r=compare(balls,rows)
assert r['exact']==1 and r['comparisons'][0]['no_ball_events_excluded']==1
print('V5.2 six synthetic checks passed')
