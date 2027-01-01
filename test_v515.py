from summary_v515 import inspect
r=inspect([{'table':0,'cells':['Extras','34'],'links':[]},{'table':0,'cells':['A','5'],'links':['/player/a']}])
assert len(r['unlinked_summary_candidates'])==1
assert r['unlinked_summary_candidates'][0]['labels']==['extras']
print('V5.15 summary row test passed')
