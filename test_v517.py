import re
from verify_v517 import verify
rows=[{'table':0,'cells':['Extras','34'],'links':[]},{'table':0,'cells':['TOTAL','20 Overs (Run Rate: 4.80)','96'],'links':[]}]
r=verify(rows,[],'test-match')
assert r['source_total']==96 and r['source_extras']==34
assert r['published_wickets_verified'] is False
print('V5.17 diagnostic regression passed')
