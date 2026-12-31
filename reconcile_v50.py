"""V5.0: row-aware duck SVG and batting reconciliation, provisional only."""
import json,re
from pathlib import Path
from collections import defaultdict
from playwright.sync_api import sync_playwright
URL='https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north'
WICKET=re.compile(r'Out!\s*(Run Out|Caught|Bowled|LBW|Stumped)\.\s*(.*?)\s+to\s+(.*?)\s*:\s*(.*?)\s+dismissed',re.I|re.S)
PAIR=re.compile(r'^(.+?)\s+to\s+(.+?)\s*:\s*(.+)$',re.I)
def key(s):
 p=re.sub(r'[^a-z ]','',s.casefold()).split();return (p[0][0],p[-1]) if len(p)>1 else None
def score(text,svg=False,did_bat=False):
 t=text.strip().replace('*','')
 if t.isdecimal():return int(t)
 if '🦆' in t or t.casefold()=='duck':return 0
 if not t and svg and did_bat:return 0 # Match-specific candidate; still provisional.
 return None
def parse(text):
 w=WICKET.search(text)
 if w:
  d=w.group(4).strip();m=re.fullmatch(r'(\d+)\s+runs?\s*,\s*(.+)',d,re.I)
  return w.group(3).strip(),int(m.group(1)) if m else 0
 for line in text.splitlines():
  m=PAIR.fullmatch(line.strip())
  if not m:continue
  t=re.sub(r'\s+','',m.group(3).casefold())
  if t in ('norun','dotball'):return m.group(2),0
  n=re.fullmatch(r'(\d+)runs?(?:,1nb)?',t)
  if n:return m.group(2),int(n.group(1))
  if re.fullmatch(r'\d+(?:wd|nb|b|lb)',t):return m.group(2),0
  return m.group(2),None
 return None,None
def compare(balls,rows):
 groups=defaultdict(lambda:{'runs':0,'unknown':0})
 for text in balls:
  name,runs=parse(text)
  if not name:continue
  g=groups[key(name)]
  if runs is None:g['unknown']+=1
  else:g['runs']+=runs
 official=defaultdict(list)
 for row in rows:
  if not row.get('name'):continue
  value=score(row['runs_text'],row['has_svg'],row['did_bat'])
  if value is not None:official[key(row['name'])].append(value)
 comparisons=[]
 for k,g in groups.items():
  opts=official.get(k,[])
  diff=g['runs']-opts[0] if len(opts)==1 and g['unknown']==0 else None
  comparisons.append({'match':'PROVISIONAL' if len(opts)==1 else 'AMBIGUOUS','known_runs':g['runs'],'published':opts[0] if len(opts)==1 else None,'difference':diff,'unknown_events':g['unknown']})
 return {'compared':len(comparisons),'exact':sum(x['difference']==0 for x in comparisons),'comparisons':comparisons,'fully_verified':False}
def main():
 out=Path('output');out.mkdir(exist_ok=True)
 with sync_playwright() as p:
  browser=p.chromium.launch(headless=True);page=browser.new_page()
  try:
   r=page.goto(URL+'?tab=ball-by-ball',wait_until='domcontentloaded',timeout=45000);page.wait_for_timeout(3000);b=r.status if r else None
   balls=page.evaluate('''() => [...document.querySelectorAll('article ul > li')].map(x=>x.innerText||'')''') if b==200 else []
   r=page.goto(URL+'?tab=scorecard',wait_until='domcontentloaded',timeout=45000);page.wait_for_timeout(3000);s=r.status if r else None
   rows=page.evaluate('''() => {const t=document.querySelector('table');if(!t)return [];return [...t.querySelectorAll('tr')].slice(1).map(tr=>{const c=[...tr.querySelectorAll('th,td')];if(c.length<4)return null;return {name:(c[0].innerText||'').trim(),runs_text:(c[2].innerText||'').trim(),has_svg:!!c[2].querySelector('svg'),did_bat:!/(did not bat)/i.test(tr.innerText||'')};}).filter(Boolean)}''') if s==200 else []
  finally:browser.close()
 report={'http_status':{'ball_by_ball':b,'scorecard':s},'status':'ACCESS_FAILED' if b!=200 or s!=200 else 'PROVISIONAL_COMPARISON','match_accepted':False}
 if report['status']!='ACCESS_FAILED':report['batting']=compare(balls,rows)
 report['privacy']='No player names or raw HTML exported.'
 (out/'v50_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 print(json.dumps({'status':report['status'],'exact':report.get('batting',{}).get('exact',0)}))
if __name__=='__main__':main()
