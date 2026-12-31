from duck_v49 import parse_score
assert parse_score('🦆')==0
assert parse_score('7*')==7
assert parse_score('') is None
assert parse_score('',has_duck_icon=True)==0
assert parse_score('unrecognised') is None
print('Five duck-cell parser checks passed')
