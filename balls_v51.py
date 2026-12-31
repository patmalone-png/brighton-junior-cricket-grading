"""V5.1 provisional balls-faced reconciliation for public Play Cricket match."""
import json,re
from pathlib import Path
from collections import defaultdict
from playwright.sync_api import sync_playwright
URL='https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north'
WICKET=re.compile(r'Out!\s*(Run Out|Caught|Bowled|LBW|Stumped)\.\s*(.*?)\s+to\s+(.*?)\s*:\s*(.*?)\s+dismissed',re.I|re.S)
PAIR=re.compile(r'^(.+?)\s+to\s+(.+?)\s*:\s*(.+)$',re.I)
def key(s):
 p=re.sub(r'[^a-z ]','',s.casefold()).split();return (p[0][0],p[-1]) if len(p)>1 else None
def ball(text):
 w=WICKET.search(text)
 if w:return w.group(3).strip(),1,'WICKET_PROVISIONAL'
 for line in text.splitlines():
  m=PAIR.fullmatch(line.strip())
  if not m:continue
  t=re.sub(r'\s+','',m.group(3).casefold())
  if re.fullmatch(r'\d+wd',t):return m.group(2).strip(),0,'WIDE'
  if re.fullmatch(r'\d+nb',t) or re.fullmatch(r'\d+runs?,1nb',t):return m.group(2).strip(),1,'NO_BALL'
  if t in ('norun','dotball') or re.fullmatch(r'\d+(?:runs?|b|lb)',t):return m.group(2).strip(),1,'OTHER'
  return m.group(2).strip(),None,'UNKNOWN'
 return None,None,'UNPARSED'
def compare(deliveries,rows):
 groups=defaultdict(lambda:{'balls':0,'unknown':0})
 for text in deliveries:
  name,n,reason=ball(text)
  if not name:continue
  g=groups[key(name)]
  if n is None:g['unknown']+=1
  else:g['balls']+=n
 official=defaultdict(list)
 for row in rows:
  if len(row)<4:continue
  try: n=int(row[3].strip())
  except ValueError:continue
  if row[0].strip():official[key(row[0])].append(n)
 results=[]
 for k,g in groups.items():
  opts=official.get(k,[])
  diff=g['balls']-opts[0] if len(opts)==1 and g['unknown']==0 else None
  results.append({'match':'PROVISIONAL' if len(opts)==1 else 'AMBIGUOUS','calculated_balls':g['balls'],'published_balls':opts[0] if len(opts)==1 else None,'difference':diff,'unknown_events':g['unknown']})
 return {'compared':len(results),'exact':sum(x['difference']==0 for x in results),'comparisons':results,'fully_verified':False}
def main():
 out=Path('output');out.mkdir(exist_ok=True)
 with sync_playwright() as p:
  browser=p.chromium.launch(headless=True);page=browser.new_page()
  try:
   r=page.goto(URL+'?tab=ball-by-ball',wait_until='domcontentloaded',timeout=45000);page.wait_for_timeout(3000);b=r.status if r else None
   balls=page.evaluate('''() => [...document.querySelectorAll('article ul > li')].map(x=>x.innerText||'')''') if b==200 else []
   r=page.goto(URL+'?tab=scorecard',wait_until='domcontentloaded',timeout=45000);page.wait_for_timeout(3000);s=r.status if r else None
   rows=page.evaluate('''() => {const t=document.querySelector('table');return t?[...t.querySelectorAll('tr')].slice(1).map(tr=>[...tr.querySelectorAll('th,td')].map(c=>(c.innerText||'').trim())):[]}''') if s==200 else []
  finally:browser.close()
 report={'http_status':{'ball_by_ball':b,'scorecard':s},'status':'ACCESS_FAILED' if b!=200 or s!=200 else 'PROVISIONAL_BALLS_COMPARISON','match_accepted':False}
 if report['status']!='ACCESS_FAILED':report['balls_faced']=compare(balls,rows)
 report['privacy']='No player names or raw delivery descriptions exported.'
 (out/'v51_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 print(json.dumps({'status':report['status'],'exact':report.get('balls_faced',{}).get('exact',0)}))
if __name__=='__main__':main()
