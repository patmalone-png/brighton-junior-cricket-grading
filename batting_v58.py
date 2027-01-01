import re
from collections import defaultdict
from bowling_v57 import key
PAIR=re.compile(r'^(.+?)\s+to\s+(.+?)\s*:\s*(.+)$',re.I)
WICKET=re.compile(r'Out!\s*(Run Out|Caught|Bowled|LBW|Stumped)\.\s*(.*?)\s+to\s+(.*?)\s*:\s*(.*?)\s+dismissed',re.I|re.S)
def batting_compare(sections,tables,duck_keys=None):
 duck_keys=duck_keys or set();bat=defaultdict(lambda:{'runs':0,'balls':0,'unknown':0})
 for section in sections:
  for row in section:
   text=row['text'];w=WICKET.search(text)
   if w:
    striker=w.group(3);m=re.fullmatch(r'(\d+)\s+runs?\s*,\s*(.+)',w.group(4).strip(),re.I);runs=int(m.group(1)) if m else 0;legal=1
   else:
    m=next((z for line in text.splitlines() if (z:=PAIR.fullmatch(line.strip()))),None)
    if not m:continue
    striker=m.group(2);t=re.sub(r'\s+','',m.group(3).lower());runs=0
    if re.fullmatch(r'\d+runs?(?:,1nb)?',t):runs=int(re.match(r'\d+',t).group())
    elif not (t in ('norun','dotball') or re.fullmatch(r'\d+(wd|nb|b|lb)',t)):runs=None
    legal=int('nb' not in t and 'wd' not in t)
   g=bat[key(striker)];g['balls']+=legal
   if runs is None:g['unknown']+=1
   else:g['runs']+=runs
 official=defaultdict(list)
 if tables:
  for row in tables[0][1:]:
   if len(row)<4:continue
   try:balls=int(row[3].strip())
   except ValueError:continue
   raw=row[2].strip();clean=raw.rstrip('*').strip()
   runs=int(clean) if clean.isdecimal() else (0 if (raw.lower() in ('duck','🦆') or ('🦆' in raw)) or (not raw and key(row[0]) in duck_keys) else None)
   official[key(row[0])].append((runs,balls))
 comparisons=[]
 for k,g in bat.items():
  opts=official.get(k,[]);r,b=opts[0] if len(opts)==1 else (None,None)
  comparisons.append({'player_key':list(k) if k else None,'calculated_runs':g['runs'],'calculated_balls':g['balls'],'published_runs':r,'published_balls':b,'run_difference':g['runs']-r if r is not None and not g['unknown'] else None,'ball_difference':g['balls']-b if b is not None and not g['unknown'] else None,'unknown':g['unknown']})
 return {'players':len(comparisons),'comparisons':comparisons,'runs_reconciled':bool(comparisons) and all(x['run_difference']==0 for x in comparisons),'balls_reconciled':bool(comparisons) and all(x['ball_difference']==0 for x in comparisons)}
