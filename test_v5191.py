from source_mapping_v5191 import inspect
r=inspect([{'tag':'h2','text':'McKinnon 3/96'},{'tag':'button','role':'button','text':'1st innings'}])
assert r['score_candidate_elements']==1 and r['innings_control_candidates']==1
assert not r['innings_identity_verified']
print('V5.19.1 mapping tests passed')
