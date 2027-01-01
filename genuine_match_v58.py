"""Conservative name evidence matching; names never leave the report."""
import re,hashlib,collections
from player_identity_v58 import UUID

def norm(s):
 return ' '.join(re.findall(r'[a-z0-9]+',s.casefold()))
def compatible(a,b):
 a=norm(a).split();b=norm(b).split()
 if not a or not b:return False
 if a==b:return True
 return len(a)==len(b) and all(x==y or (len(x)==1 and y.startswith(x)) or (len(y)==1 and x.startswith(y)) for x,y in zip(a,b))
def match(rows,sections,match_id,innings):
 mentions={'batter':set(),'bowler':set()};formats=collections.Counter()
 for group in sections:
  for d in group:
   text=d.get('text','')
   for line in text.splitlines():
    m=re.search(r'^\s*(.{2,90}?)\s+to\s+(.{2,90}?)(?:\s*[:,]|\s+-\s+|$)',line,re.I)
    if m:
     mentions['bowler'].add(norm(m.group(1)));mentions['batter'].add(norm(m.group(2)));formats['bowler_to_batter']+=1
 result=[];linked=0;ambiguous=0
 for table in sorted({r.get('table') for r in rows}):
  role={0:'batter',1:'bowler',2:'fielding'}.get(table,'other')
  for pos,row in enumerate(r for r in rows if r.get('table')==table):
   cells=row.get('cells') or []
   if not cells or norm(cells[0]) in ('total','extras','fall of wickets','batting','bowling'):continue
   ids={m.group().lower() for url in row.get('links',[]) for m in UUID.finditer(url)}
   candidates=[n for n in mentions.get(role,set()) if compatible(cells[0],n)]
   unique=len(candidates)==1 and sum(compatible(cells[0],(r.get('cells') or [''])[0]) for r in rows if r.get('table')==table)==1
   good=unique and len(ids)==1
   if len(candidates)>1:ambiguous+=1
   token=next(iter(ids)) if len(ids)==1 else f'{innings}:{table}:{pos}'
   result.append({'role':role,'row':pos,'reference':hashlib.sha256(f'{match_id}:{token}'.encode()).hexdigest()[:20],'name_uuid_match':'UNIQUE' if good else 'UNVERIFIED','statistics_verified':False,'season_aggregation_eligible':False})
   linked+=int(good)
 return {'innings':innings,'rows':len(result),'commentary_formats':dict(formats),'unique_name_uuid_matches':linked,'ambiguous_names':ambiguous,'fully_verified':0,'attribution_verified':False,'private_nonblocking':True,'rows_detail':result}
