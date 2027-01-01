from full_match_v520 import inventory,candidates
r=inventory([{'team':'A','score':96,'wickets':3},{'team':'B','score':82,'wickets':5}], 'match-id',round_number=7)
assert r['observed_count']==2 and not r['full_match_accepted']
assert candidates('3-96 and 5-82')==[{'wickets':3,'runs':96},{'wickets':5,'runs':82}]
print('V5.20 full-match tests passed')
