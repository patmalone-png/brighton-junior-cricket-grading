"""Brighton 5.7.4: custom runs conceded, batted runs and safe scorecard mapping."""
import json,re
from pathlib import Path
from collections import defaultdict
from playwright.sync_api import sync_playwright
URL='https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north'
W=re.compile(r'Out!\s*(Run Out|Caught|Bowled|LBW|Stumped)\.\s*(.*?)\s+to\s+(.*?)\s*:\s*(.*?)\s+dismissed',re.I|re.S)
P=re.compile(r'^(.+?)\s+to\s+(.+?)\s*:\s*(.+)$',re.I)
def key(s):
 p=re.sub('[^a-z ]','',s.lower()).split();return (p[0][0],p[-1]) if len(p)>1 else None
def event(text):
 w=W.search(text)
 if w:
  m=re.fullmatch(r'(\d+)\s+runs?\s*,\s*(.+)',w.group(4).strip(),re.I);run=int(m.group(1)) if m else 0
  return w.group(2),dict(legal=1,batted=run,byes=0,leg_byes=0,wides=0,no_balls=0,wickets=int(w.group(1).lower()!='run out'))
 for line in text.splitlines():
  m=P.fullmatch(line.strip())
  if not m:continue
  t=re.sub(r'\s+','',m.group(3).lower());v=dict(legal=1,batted=0,byes=0,leg_byes=0,wides=0,no_balls=0,wickets=0)
  if t in ('norun','dotball'):pass
  elif re.fullmatch(r'\d+wd',t):v.update(legal=0,wides=int(t[:-2]))
  elif t=='1nb':v.update(legal=0,no_balls=1)
  elif re.fullmatch(r'\d+runs?,1nb',t):v.update(legal=0,no_balls=1,batted=int(re.match(r'\d+',t).group()))
  elif re.fullmatch(r'\d+runs?',t):v['batted']=int(re.match(r'\d+',t).group())
  elif re.fullmatch(r'\d+lb',t):v['leg_byes']=int(t[:-2])
  elif re.fullmatch(r'\d+b',t):v['byes']=int(t[:-1])
  else:return m.group(1),None
  return m.group(1),v
 return None,None
def compare(sections,tables):
 groups=defaultdict(lambda:dict(legal=0,credited=0,attempts=0,batted=0,byes=0,leg_byes=0,wides=0,no_balls=0,wickets=0,maidens=0,unknown=0))
 for sec in sections:
  rows=list(reversed(sec));parsed=[event(r['text']) for r in rows]
  for name,v in parsed:
   if not name:continue
   g=groups[key(name)];g['attempts']+=1
   if v is None:g['unknown']+=1;continue
   for k,n in v.items():g[k]+=n
   g['credited']+=v['legal']
  legal=sum(v['legal'] for _,v in parsed if v)
  ref=int(rows[0]['label'].split('.')[0]) if rows else None
  deemed=ref!=19 and len(rows)==8 and legal==5 and all(v is not None for _,v in parsed)
  if deemed and parsed[-1][0]:groups[key(parsed[-1][0])]['credited']+=1
  if legal+int(deemed)==6 and all(v is not None and sum(v[k] for k in ('batted','byes','leg_byes','wides','no_balls'))==0 for _,v in parsed):
   for k in {key(n) for n,_ in parsed if n}:groups[k]['maidens']+=1
 table=tables[1] if len(tables)>1 else []
 # Fixed verified display order: Bowling, O, M, R, W, Econ, Wd, NB.
 official=defaultdict(list)
 for row in table[1:]:
  if len(row)>=8:official[key(row[0])].append(row)
 comparisons=[]
 for k,g in groups.items():
  matches=official.get(k,[]);row=matches[0] if len(matches)==1 else None
  runs=g['batted']+g['byes']+g['leg_byes']+g['wides']+g['no_balls']
  calc={'overs':f"{g['credited']//6}.{g['credited']%6}",'maidens':g['maidens'],'runs_conceded':runs,'batted_runs':g['batted'],'wickets':g['wickets'],'wides':g['wides'],'no_balls':g['no_balls']}
  positions={'overs':1,'maidens':2,'runs_conceded':3,'wickets':4,'wides':6,'no_balls':7}
  published={};differences={}
  for field,i in positions.items():
   raw=row[i] if row else None;published[field]=raw
   try:
    if field=='overs':
     parts=raw.split('.');n=int(parts[0])*6+(int(parts[1]) if len(parts)>1 else 0)
     differences[field]=g['credited']-n
    else:differences[field]=calc[field]-int(raw)
   except (ValueError,TypeError,IndexError,AttributeError):differences[field]=None
  comparisons.append({'identity_match':'PROVISIONAL' if row else 'AMBIGUOUS','calculated':calc,'published':published,'differences':differences,'attempts':g['attempts'],'genuine_legal':g['legal'],'credited':g['credited'],'byes':g['byes'],'leg_byes':g['leg_byes'],'unknown':g['unknown']})
 return {'bowlers':len(groups),'comparisons':comparisons,'fully_verified':False,'match_accepted':False,'definition':'Brighton runs conceded includes all team runs; batted runs includes bat runs only.'}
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
 report['privacy']='No player names or raw delivery descriptions exported.'
 (out/'v57_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
if __name__=='__main__':main()
