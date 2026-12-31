"""V5.3 conservative bowling reconciliation: runs, legal balls, wickets, extras."""
import json,re
from pathlib import Path
from collections import defaultdict
from playwright.sync_api import sync_playwright
URL='https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north'
PAIR=re.compile(r'^(.+?)\s+to\s+(.+?)\s*:\s*(.+)$',re.I)
WICKET=re.compile(r'Out!\s*(Run Out|Caught|Bowled|LBW|Stumped)\.\s*(.*?)\s+to\s+(.*?)\s*:\s*(.*?)\s+dismissed',re.I|re.S)
def key(s):
 p=re.sub(r'[^a-z ]','',s.casefold()).split();return (p[0][0],p[-1]) if len(p)>1 else None
def parse(text):
 w=WICKET.search(text)
 if w:
  kind=w.group(1).lower();d=w.group(4).strip();m=re.fullmatch(r'(\d+)\s+runs?\s*,\s*(.+)',d,re.I)
  if kind=='run out':return w.group(2),{'legal':1,'attempts':1,'runs':int(m.group(1)) if m else 0,'wickets':0,'wides':0,'no_balls':0}
  return w.group(2),{'legal':1,'attempts':1,'runs':0,'wickets':1,'wides':0,'no_balls':0}
 for line in text.splitlines():
  m=PAIR.fullmatch(line.strip())
  if not m:continue
  t=re.sub(r'\s+','',m.group(3).lower());v={'legal':1,'attempts':1,'runs':0,'wickets':0,'wides':0,'no_balls':0}
  if t in ('norun','dotball'):pass
  elif re.fullmatch(r'\d+wd',t):v.update(legal=0,runs=int(t[:-2]),wides=int(t[:-2]))
  elif re.fullmatch(r'1nb',t):v.update(legal=0,runs=1,no_balls=1)
  elif re.fullmatch(r'\d+runs?,1nb',t):v.update(legal=0,runs=int(re.match(r'\d+',t).group())+1,no_balls=1)
  elif re.fullmatch(r'\d+runs?',t):v['runs']=int(re.match(r'\d+',t).group())
  elif re.fullmatch(r'\d+(?:b|lb)',t):pass
  else:return m.group(1),None
  return m.group(1),v
 return None,None
def overs(balls):return f'{balls//6}.{balls%6}'
def compare(deliveries,rows):
 groups=defaultdict(lambda:{'legal':0,'attempts':0,'runs':0,'wickets':0,'wides':0,'no_balls':0,'unknown':0})
 for text in deliveries:
  name,v=parse(text)
  if not name:continue
  g=groups[key(name)]
  if v is None:g['unknown']+=1
  else:
   for k,n in v.items():g[k]+=n
 # No hard-coded scorecard column positions: report provisional aggregates until header mapping is confirmed.
 results=[{'calculated_overs':overs(g['legal']),'legal_balls':g['legal'],'attempts':g['attempts'],'runs_conceded':g['runs'],'wickets':g['wickets'],'wide_runs':g['wides'],'no_ball_runs':g['no_balls'],'unknown_events':g['unknown']} for g in groups.values()]
 return {'bowlers':len(results),'calculated':results,'scorecard_row_count':len(rows),'numerical_reconciliation':'NOT_VERIFIED_COLUMN_MAPPING','match_accepted':False}
def main():
 out=Path('output');out.mkdir(exist_ok=True)
 with sync_playwright() as p:
  browser=p.chromium.launch(headless=True);page=browser.new_page()
  try:
   r=page.goto(URL+'?tab=ball-by-ball',wait_until='domcontentloaded',timeout=45000);page.wait_for_timeout(3000);b=r.status if r else None
   deliveries=page.evaluate('''() => [...document.querySelectorAll('article ul > li')].map(x=>x.innerText||'')''') if b==200 else []
   r=page.goto(URL+'?tab=scorecard',wait_until='domcontentloaded',timeout=45000);page.wait_for_timeout(3000);s=r.status if r else None
   tables=page.evaluate('''() => [...document.querySelectorAll('table')].map(t=>[...t.querySelectorAll('tr')].map(tr=>[...tr.querySelectorAll('th,td')].map(c=>(c.innerText||'').trim())))''') if s==200 else []
  finally:browser.close()
 report={'http_status':{'ball_by_ball':b,'scorecard':s},'status':'ACCESS_FAILED' if b!=200 or s!=200 else 'PROVISIONAL_BOWLING','match_accepted':False}
 if report['status']!='ACCESS_FAILED':report['bowling']=compare(deliveries,tables[1] if len(tables)>1 else [])
 report['privacy']='No player names or raw event descriptions exported.'
 (out/'v53_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 print(json.dumps({'status':report['status'],'bowlers':report.get('bowling',{}).get('bowlers',0)}))
if __name__=='__main__':main()
