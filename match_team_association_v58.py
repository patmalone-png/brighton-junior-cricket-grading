"""Associate published innings selector labels to teams; fail closed on format."""
import re

def associate(labels, expected=('McKinnon U12 1','Brighton U12 2')):
    mapping={'MCK':expected[0],'BRI':expected[1]}
    out=[]
    for i,label in enumerate(labels):
        m=re.search(r'\b(1st|2nd)\s+(MCK|BRI)\s+(\d+)[-/](\d+)\b', ' '.join(str(label).split()),re.I)
        if not m:return {'verified':False,'innings':out,'reason':'Unrecognised innings selector label'}
        period,abbr,wickets,runs=m.groups()
        out.append({'index':i,'period':period.lower(),'team':mapping[abbr.upper()],'runs':int(runs),'wickets':int(wickets)})
    valid=(len(out)==4 and len({(x['team'],x['period']) for x in out})==4 and all(sum(x['team']==team for x in out)==2 for team in expected))
    return {'verified':valid,'innings':out,'reason':None if valid else 'Incomplete or duplicated team-period association'}
