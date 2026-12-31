"""Conservative batting reconciliation; null on ambiguous outcomes."""
import re
from collections import defaultdict
from bowling_v57 import key
PAIR=re.compile(r'^(.+?)\s+to\s+(.+?)\s*:\s*(.+)$',re.I)
WICKET=re.compile(r'Out!\s*(Run Out|Caught|Bowled|LBW|Stumped)\.\s*(.*?)\s+to\s+(.*?)\s*:\s*(.*?)\s+dismissed',re.I|re.S)
def batting_compare(sections,tables):
 bat=defaultdict(lambda:{'runs':0,'balls':0,'unknown':0})
 for section in sections:
  for row in section:
   text=row['text'];w=WICKET.search(text)
   if w:
    striker=w.group(3);detail=w.group(4).strip();m=re.fullmatch(r'(\d+)\s+runs?\s*,\s*(.+)',detail,re.I)
    runs=int(m.group(1)) if m else 0;legal=1
   else:
    match=next((m for line in text.splitlines() if (m:=PAIR.fullmatch(line.strip()))),None)
    if not match:continue
    striker=match.group(2);t=re.sub(r'\s+','',match.group(3).lower());runs=0
    if re.fullmatch(r'\d+runs?(?:,1nb)?',t):runs=int(re.match(r'\d+',t).group())
    elif not (t in ('norun','dotball') or re.fullmatch(r'\d+(wd|nb|b|lb)',t)):runs=None
    legal=0 if 'nb' in t or 'wd' in t else 1
   g=bat[key(striker)];g['balls']+=legal
   if runs is None:g['unknown']+=1
   else:g['runs']+=runs
 official=defaultdict(list)
 if tables:
  for row in tables[0][1:]:
   if len(row)<4:continue
   try:official[key(row[0])].append((int(row[2]) if row[2].isdigit() else (0 if row[2] in ('🦆','duck') else None),int(row[3])))
   except ValueError:pass
 comparisons=[]
 for k,g in bat.items():
  o=official.get(k,[]);r,b=o[0] if len(o)==1 else (None,None)
  comparisons.append({'calculated_runs':g['runs'],'calculated_balls':g['balls'],'published_runs':r,'published_balls':b,'run_difference':g['runs']-r if r is not None and not g['unknown'] else None,'ball_difference':g['balls']-b if b is not None and not g['unknown'] else None,'unknown':g['unknown']})
 return {'players':len(comparisons),'comparisons':comparisons,'runs_reconciled':bool(comparisons) and all(x['run_difference']==0 for x in comparisons),'balls_reconciled':bool(comparisons) and all(x['ball_difference']==0 for x in comparisons)}
