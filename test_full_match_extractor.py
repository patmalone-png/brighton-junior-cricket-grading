from full_match_extractor import summarise
r=summarise([{'score':'3-96','ancestor_tags':['span','label'],'nearby_tables':1},{'score':'5-82','nearby_tables':0}])
assert r['count']==2 and not r['all_occurrences_reconciled']
print('Full match extraction structure test passed')
