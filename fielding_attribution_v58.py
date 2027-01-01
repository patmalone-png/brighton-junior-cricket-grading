"""Conservative fielding evidence audit: no inferred fielder from dismissal totals."""
import re
from genuine_match_v58 import norm, compatible

def audit(rows, sections, match_id, innings):
    fielders=[r for r in rows if r.get('table')==2]
    names=[(r.get('cells') or [''])[0] for r in fielders]
    events=[]
    for group in sections:
        for delivery in group:
            text=delivery.get('text','')
            for line in text.splitlines():
                kind=None; candidate=None
                m=re.search(r'caught\s+by\s+([^,;\n]+)',line,re.I)
                if m:kind='catch';candidate=m.group(1)
                else:
                    m=re.search(r'run\s*out\s*\(([^)]+)\)',line,re.I)
                    if m:kind='run_out';candidate=m.group(1)
                if not kind:continue
                matches=[i for i,n in enumerate(names) if compatible(n,candidate)]
                events.append({'type':kind,'identity_status':'UNIQUE' if len(matches)==1 else 'UNRESOLVED','fielding_row':matches[0] if len(matches)==1 else None,'season_aggregation_eligible':len(matches)==1})
    return {'innings':innings,'events':events,'unique_attributions':sum(e['identity_status']=='UNIQUE' for e in events),'unresolved':sum(e['identity_status']!='UNIQUE' for e in events),'complete':False,'privacy_nonblocking':True}
