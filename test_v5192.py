from parent_probe_v5192 import summarise
r=summarise([{'ancestor_tags':['div','main'],'attribute_names':['data-testid'],'score_patterns':1}])
assert r['tables']==1 and not r['innings_identity_verified']
print('V5.19.2 parent probe passed')
