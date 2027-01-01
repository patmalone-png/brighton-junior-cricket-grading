from row_audit_v514 import audit
r=audit([{'table':0,'cells':['A','7'],'links':['/player/a']},{'table':1,'cells':['A','2'],'links':['/player/a']},{'table':1,'cells':['Total','96'],'links':[]}])
assert r['tokens_in_both_batting_and_bowling']==1
assert len(r['unlinked_row_shapes'])==1
assert not r['stable_ids_verified']
print('V5.14 row audit passed')
