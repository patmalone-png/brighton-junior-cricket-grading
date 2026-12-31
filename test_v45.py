from reconcile_v45 import identity
assert identity('Out! Run Out. F Skurrie to F Wilson : 1 run, I Azar dismissed')==('F Skurrie','F Wilson','I Azar',1)
assert identity('Out! Run Out. J Taylor to L Liyanage : L Liyanage dismissed\nR 4 B 5')==('J Taylor','L Liyanage','L Liyanage',None)
assert identity('B Bowler to A Batter : 1lb')==('B Bowler','A Batter',None,None)
print('V4.5 synthetic identity tests passed')
