"""Exact delivery-name to scorecard UUID matcher. Never match by row order."""
import re, hashlib
from player_identity_v58 import UUID

def norm(s):
    return re.sub(r'[^a-z0-9]+',' ',s.casefold()).strip()

def match(rows, sections, match_id, innings):
    deliveries=[d.get('text','') for group in sections for d in group]
    mentions={'batter':set(),'bowler':set()}
    for text in deliveries:
        m=re.search(r'(?m)^\s*([^\n:]{2,80}?)\s+to\s+([^\n:]{2,80}?)(?:\s*[:,-]|\s*$)',text)
        if m:
            mentions['bowler'].add(norm(m.group(1)))
            mentions['batter'].add(norm(m.group(2)))
    result=[]
    for table in sorted({r.get('table') for r in rows}):
        group=[r for r in rows if r.get('table')==table]
        role='batter' if table==0 else 'bowler' if table==1 else 'fielding'
        for pos,row in enumerate(group):
            cells=row.get('cells') or []
            if not cells or norm(cells[0]) in ('total','extras','batting','bowling','fall of wickets'):continue
            links=row.get('links') or []
            ids={m.group().lower() for link in links for m in UUID.finditer(link)}
            name=norm(cells[0]); matched=bool(name) and name in mentions.get(role,set())
            status='NAME_MATCH_UUID_LINKED' if matched and len(ids)==1 else 'UNVERIFIED'
            token=next(iter(ids)) if len(ids)==1 else f'{innings}:{table}:{pos}'
            result.append({'role':role,'row':pos,'reference':hashlib.sha256(f'{match_id}:{token}'.encode()).hexdigest()[:20], 'status':status,'statistics_verified':False,'season_aggregation_eligible':False})
    return {'innings':innings,'rows':len(result),'name_uuid_links':sum(x['status']=='NAME_MATCH_UUID_LINKED' for x in result),'fully_verified':0,'attribution_verified':False,'private_nonblocking':True,'rows_detail':result}
