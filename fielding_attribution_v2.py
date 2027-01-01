"""Fielding attribution from scorecard FIELDING and FALL OF WICKETS, with optional profile corroboration."""
import re, hashlib
from collections import Counter
def compatible(a,b):
    a=a.lower().split(); b=b.lower().split()
    return len(a)==len(b) and all(x==y or (len(x)==1 and y.startswith(x)) or (len(y)==1 and x.startswith(y)) for x,y in zip(a,b))
UUID=re.compile(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}',re.I)

def _integer(v):
    try: return int(str(v).strip())
    except (ValueError, TypeError): return None

def audit(rows, fall_of_wickets, match_id, innings, profile_stats=None):
    fielders=[]
    for row in rows:
        if row.get('table') != 2: continue
        cells=row.get('cells') or []
        if len(cells)<4: continue
        values=[_integer(x) for x in cells[1:4]]
        if any(v is None for v in values): continue
        ids={m.group().lower() for link in row.get('links',[]) for m in UUID.finditer(link)}
        ref=hashlib.sha256(f'{match_id}:{next(iter(ids)) if len(ids)==1 else f"private:{innings}:{len(fielders)}"}'.encode()).hexdigest()[:20]
        fielders.append({'name':cells[0], 'reference':ref,'identity':'LINKED' if len(ids)==1 else 'PROVISIONAL','published':dict(zip(('catches','run_outs','stumpings'),values))})
    evidence=Counter(); unresolved=[]
    for text in fall_of_wickets:
        for kind,pattern in [('catches',r'c:\s*([^,)]+)'),('run_outs',r'run out\s*\(([^)]+)\)'),('stumpings',r'st:\s*([^,)]+)')]:
            m=re.search(pattern,text,re.I)
            if not m: continue
            candidates=[x.strip() for x in m.group(1).split(',')] if kind=='run_outs' else [m.group(1).strip()]
            for candidate in candidates:
                candidate=re.sub(r'\s+b:\s*.*$','',candidate,flags=re.I).strip()
                matches=[f for f in fielders if compatible(candidate,f['name'])]
                if len(matches)==1: evidence[(matches[0]['reference'],kind)]+=1
                else: unresolved.append({'type':kind,'reason':'ambiguous_or_unlinked_fielder'})
    output=[]
    for f in fielders:
        observed={k:evidence[(f['reference'],k)] for k in f['published']}
        profile=(profile_stats or {}).get(f['reference'])
        agrees=observed==f['published']
        corroborated=profile is not None and all(profile.get(k)==v for k,v in f['published'].items())
        output.append({'reference':f['reference'],'identity':f['identity'],'published':f['published'],'fall_of_wickets':observed,'scorecard_fow_agree':agrees,'profile_corroborated':corroborated,'profile_available':profile is not None,'wicketkeeper_catches':profile.get('wicketkeeper_catches') if profile else None,'status':'VERIFIED' if agrees and f['identity']=='LINKED' else 'REVIEW','season_aggregation_eligible':agrees and f['identity']=='LINKED'})
    return {'innings':innings,'fielders':output,'unresolved_events':unresolved,'profile_optional':True,'complete':bool(output) and all(x['status']=='VERIFIED' for x in output) and not unresolved}
