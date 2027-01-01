from consolidated_numeric import reconcile
r=reconcile([{'index':0,'sections':[],'tables':[]}])
assert r['innings'][0]['status']=='REVIEW_REQUIRED' and not r['all_accepted']
print('Consolidated numerical test passed')
