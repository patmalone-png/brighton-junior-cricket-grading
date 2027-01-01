from selector_probe_v5194 import summarise
r=summarise([{'tag':'button','selected':'true','has_innings_word':True}])
assert r['candidate_count']==1 and r['candidates'][0]['selected']=='true'
assert not r['innings_identity_verified']
print('Selector diagnostic tests passed')
