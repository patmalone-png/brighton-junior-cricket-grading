import re
def associate(labels):
 out=[]
 for label in labels:
  m=re.search(r'(1st|2nd)\s+(MCK|BRI)\s+(\d+)[-/](\d+)',str(label),re.I)
  if not m:return {'verified':False,'innings':out}
  period,code,wickets,runs=m.groups();out.append({'period':period,'team':{'MCK':'McKinnon U12 1','BRI':'Brighton U12 2'}[code.upper()],'wickets':int(wickets),'runs':int(runs)})
 return {'verified':len(out)==4 and len({(x['period'],x['team']) for x in out})==4,'innings':out}
