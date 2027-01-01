from batting_status_v58 import classify
assert classify(['A','out','🦆','9']) == 'DUCK'
assert classify(['B','out','0','2']) == 'DUCK'
assert classify(['C','not out','12','14']) == 'BATTED'
assert classify(['D','did not bat','','']) == 'DID_NOT_BAT'
assert classify(['E','','','']) == 'UNRESOLVED'
print('Batting status tests passed')
