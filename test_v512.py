from structure_v512 import inspect_links,inspect_scripts
r=inspect_links(['/player/abc','/player/abc','/player/def','/match/x'])
assert r['candidate_links']==3 and r['unique_candidate_tokens']==2
assert not r['stable_ids_verified']
assert inspect_scripts([{'@type':'SportsEvent'}])['json_parseable_count']==1
print('V5.12 structure tests passed')
