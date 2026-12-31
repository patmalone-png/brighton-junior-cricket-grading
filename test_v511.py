from source_probe_v511 import inspect_source
r=inspect_source('<a href="/player/abc">x</a>','Total 96/2 Extras 34 Wides 12')
assert r['candidate_player_link_count']==1
assert r['label_occurrences']['extras']==1
assert r['player_ids_verified'] is False
print('V5.11 source probe regression passed')
