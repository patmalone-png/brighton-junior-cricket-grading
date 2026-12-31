"""V5.7 bowling comparison with junior credited-ball over rule. Provisional identity matches."""
import json,re
from pathlib import Path
from collections import defaultdict
from playwright.sync_api import sync_playwright
URL='https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north'
PAIR=re.compile(r'^(.+?)\s+to\s+(.+?)\s*:\s*(.+)$',re.I)
WICKET=re.compile(r'Out!\s*(Run Out|Caught|Bowled|LBW|Stumped)\.\s*(.*?)\s+to\s+(.*?)\s*:\s*(.*?)\s+dismissed',re.I|re.S)
def key(s):
 p=re.sub('[^a-z ]','',s.casefold()).split();return (p[0][0],p[-1]) if len(p)>1 else None
def event(text):
 w=WICKET.search(text)
 if w:
  m=re.fullmatch(r'(\d+)\s+runs?\s*,\s*(.+)',w.group(4).strip(),re.I)
  runout=w.group(1).lower()=='run out'
  return w.group(2).strip(),{'legal':1,'runs':int(m.group(1)) if m and runout else 0,'wickets':0 if runout else 1,'wides':0,'no_balls':0,'team_runs':0,'byes':0,'leg_byes':0}
 for line in text.splitlines():
  m=PAIR.fullmatch(line.strip())
  if not m:continue
  t=re.sub(r'\s+','',m.group(3).lower());v={'legal':1,'runs':0,'wickets':0,'wides':0,'no_balls':0,'team_runs':0,'byes':0,'leg_byes':0}
  if t in ('norun','dotball'):pass
  elif re.fullmatch(r'\d+wd',t):v.update(legal=0,runs=int(t[:-2]),wides=int(t[:-2]))
  elif t=='1nb':v.update(legal=0,runs=1,no_balls=1)
  elif re.fullmatch(r'\d+runs?,1nb',t):v.update(legal=0,runs=int(re.match(r'\d+',t).group())+1,no_balls=1)
  elif re.fullmatch(r'\d+runs?',t):v['runs']=int(re.match(r'\d+',t).group())
  elif re.fullmatch(r'\d+lb',t):v['leg_byes']=int(t[:-2])
  elif re.fullmatch(r'\d+b',t):v['byes']=int(t[:-1])
  else:return m.group(1).strip(),None
  v['team_runs']=v['runs']+v['byes']+v['leg_byes']
  return m.group(1).strip(),v
 return None,None
def overs(n):return f'{n//6}.{n%6}'
def compare(sections,tables):
 groups=defaultdict(lambda:dict(legal=0,credited=0,attempts=0,runs=0,wickets=0,wides=0,no_balls=0,team_runs=0,byes=0,leg_byes=0,maidens=0,unknown=0))
 for section in sections:
  rows=list(reversed(section));parsed=[event(x['text']) for x in rows]
  # Brighton strict maiden: complete six credited balls, no runs of any type, no wides/no-balls.
  over_legal=sum(v['legal'] for _,v in parsed if v)
  over_ref=int(rows[0]['label'].split('.')[0]) if rows else None
  deemed=int(over_ref!=19 and len(rows)==8 and over_legal==5 and all(v is not None for _,v in parsed))
  if over_legal+deemed==6 and all(v is not None for _,v in parsed) and all(v['team_runs']==0 and v['wides']==0 and v['no_balls']==0 for _,v in parsed):
   for bowler in {key(n) for n,_ in parsed if n}:groups[bowler]['maidens']+=1
  for name,v in parsed:
   if not name:continue
   g=groups[key(name)];g['attempts']+=1
   if v is None:g['unknown']+=1
   else:
    for k,n in v.items():g[k]+=n
    g['credited']+=v['legal']
  labels={int(x['label'].split('.')[0]) for x in rows}
  ref=next(iter(labels)) if len(labels)==1 else None
  legal=sum(v['legal'] for _,v in parsed if v)
  if ref!=19 and len(rows)==8 and legal==5 and all(v is not None for _,v in parsed):
   name=parsed[-1][0]
   if name:groups[key(name)]['credited']+=1
 headers=tables[1][0] if len(tables)>1 and tables[1] else []
 # Explicit mapping from scorecard header labels, not positional assumptions.
 def col(*terms):
  for i,h in enumerate(headers):
   if any(part.strip().lower() in terms for part in h.splitlines()):return i
  return None
 idx={x:col(*opts) for x,opts in {'overs':('o','overs','ov','overs bowled'),'runs':('r','runs','runs conceded'),'wickets':('w','wkts','wickets'),'wides':('wd','wides'),'no_balls':('nb','no balls','no-balls'),'maidens':('m','maidens','maidens bowled')}.items()}
 official=defaultdict(list)
 if len(tables)>1:
  for row in tables[1][1:]:
   if row:official[key(row[0])].append(row)
 comparisons=[]
 for k,g in groups.items():
  candidates=official.get(k,[]);row=candidates[0] if len(candidates)==1 else None
  values={};differences={}
  calculated={'overs':overs(g['credited']),'runs':g['runs'],'wickets':g['wickets'],'wides':g['wides'],'no_balls':g['no_balls'],'maidens':g['maidens']}
  for metric,i in idx.items():
   raw=row[i].strip() if row and i is not None and i<len(row) else None
   values[metric]=raw
   try:
    published=int(raw) if metric!='overs' and raw is not None else raw
    differences[metric]=(g['credited']-(int(raw.split('.')[0])*6+int(raw.split('.')[1]))) if metric=='overs' else calculated[metric]-published
   except (ValueError,TypeError,AttributeError,IndexError):differences[metric]=None
  comparisons.append({'team_runs':g['team_runs'],'byes':g['byes'],'leg_byes':g['leg_byes'],'adjusted_runs':g['team_runs']-g['byes']-g['leg_byes'],'identity_match':'PROVISIONAL' if row else 'AMBIGUOUS','calculated':calculated,'published':values,'differences':differences,'attempts':g['attempts'],'genuine_legal':g['legal'],'credited':g['credited'],'unknown':g['unknown']})
 return {'bowlers':len(groups),'column_headers':headers,'comparisons':comparisons,'fully_verified':False,'match_accepted':False}
def main():
 out=Path('output');out.mkdir(exist_ok=True)
 with sync_playwright() as p:
  browser=p.chromium.launch(headless=True);page=browser.new_page()
  try:
   r=page.goto(URL+'?tab=ball-by-ball',wait_until='domcontentloaded',timeout=45000);page.wait_for_timeout(3000);b=r.status if r else None
   sections=page.evaluate('''() => [...document.querySelectorAll('article')].map(a=>[...a.querySelectorAll('ul > li')].map(li=>{const label=[...li.querySelectorAll('span')].map(x=>(x.textContent||'').trim()).find(x=>/^\\d{1,3}[.]\\d{1,2}$/.test(x));return label?{label,text:li.innerText||''}:null}).filter(Boolean)).filter(x=>x.length)''') if b==200 else []
   r=page.goto(URL+'?tab=scorecard',wait_until='domcontentloaded',timeout=45000);page.wait_for_timeout(3000);s=r.status if r else None
   tables=page.evaluate('''() => [...document.querySelectorAll('table')].map(t=>[...t.querySelectorAll('tr')].map(tr=>[...tr.querySelectorAll('th,td')].map(c=>(c.innerText||'').trim())))''') if s==200 else []
  finally:browser.close()
 report={'http_status':{'ball_by_ball':b,'scorecard':s},'status':'ACCESS_FAILED' if b!=200 or s!=200 else 'PROVISIONAL_BOWLING_COMPARISON','match_accepted':False}
 if report['status']!='ACCESS_FAILED':report['bowling']=compare(sections,tables)
 report['privacy']='No player names or raw event descriptions exported.'
 (out/'v57_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 print(json.dumps({'status':report['status'],'bowlers':report.get('bowling',{}).get('bowlers',0)}))
if __name__=='__main__':main()
