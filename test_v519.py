from match_structure_v519 import detect
assert detect('', ['A','B'], 'two-day split innings')['visible_innings_count']==2
assert not detect('', [], 'one-day')['match_structure_gate']
print('V5.19 match structure tests passed')
