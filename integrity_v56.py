"""Brighton U12-U18 over completion: eighth attempt credits a ball if needed."""
import json,re
from pathlib import Path
from playwright.sync_api import sync_playwright
URL='https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north?tab=ball-by-ball'
PAIR=re.compile(r'\bto\b.+?:\s*(.+)',re.I)
WICKET=re.compile(r'Out!\s*(Run Out|Caught|Bowled|LBW|Stumped)\.',re.I)
def kind(text):
 if WICKET.search(text):return 'LEGAL_PROVISIONAL'
 for line in text.splitlines():
  m=PAIR.search(line)
  if not m:continue
  t=re.sub(r'\s+','',m.group(1).lower())
  if re.fullmatch(r'\d+wd',t):return 'WIDE'
  if re.fullmatch(r'\d+nb',t) or re.fullmatch(r'\d+runs?,1nb',t):return 'NO_BALL'
  if t in ('norun','dotball') or re.fullmatch(r'\d+(runs?|b|lb)',t):return 'LEGAL'
 return 'UNKNOWN'
def analyse(sections):
 overs=[]
 for section in sections:
  labels=[r['label'] for r in section['rows']]
  prefixes={int(x.split('.')[0]) for x in labels}
  ref=next(iter(prefixes)) if len(prefixes)==1 else None
  events=[kind(r['text']) for r in reversed(section['rows'])]
  genuine=sum(x in ('LEGAL','LEGAL_PROVISIONAL') for x in events)
  attempts=len(events);unknown=events.count('UNKNOWN');final=ref==19
  # The eighth actual attempt completes the over even if its own delivery is legal.
  # Deemed credit is an OVER accounting adjustment, never a change to actual legality.
  deemed=int(not final and attempts==8 and genuine==5 and unknown==0)
  credited=genuine+deemed
  complete=(credited==6 and unknown==0 and (final or attempts<=8))
  overs.append({'over_reference':ref,'section_index':section['index'],'attempts':attempts,
   'genuine_legal':genuine,'deemed_eighth_ball':deemed,'credited_balls':credited,
   'wides':events.count('WIDE'),'no_balls':events.count('NO_BALL'),'unknown':unknown,
   'last_delivery_type':events[-1] if events else None,'complete':complete,'labels':labels})
 return {'over_sections':len(overs),'attempts':sum(x['attempts'] for x in overs),
  'genuine_legal':sum(x['genuine_legal'] for x in overs),'deemed_eighth_balls':sum(x['deemed_eighth_ball'] for x in overs),
  'credited_balls':sum(x['credited_balls'] for x in overs),'problem_overs':[x for x in overs if not x['complete']],
  'overs':overs,'target_met':len(overs)==20 and all(x['complete'] for x in overs),
  'rule':'Overs 1-19: six credited balls or eight attempts; eighth attempt completes over regardless of its type. Over 20: six genuinely legal deliveries.'}
def main():
 out=Path('output');out.mkdir(exist_ok=True)
 with sync_playwright() as p:
  browser=p.chromium.launch(headless=True);page=browser.new_page()
  try:
   r=page.goto(URL,wait_until='domcontentloaded',timeout=45000);page.wait_for_timeout(3500);status=r.status if r else None
   sections=page.evaluate('''() => [...document.querySelectorAll('article')].map((a,i)=>({index:i,rows:[...a.querySelectorAll('ul > li')].map(li=>{const label=[...li.querySelectorAll('span')].map(s=>(s.textContent||'').trim()).find(s=>/^\\d{1,3}[.]\\d{1,2}$/.test(s));return label?{label,text:li.innerText||''}:null}).filter(Boolean)})).filter(a=>a.rows.length)''') if status==200 else []
  finally:browser.close()
 report={'http_status':status,'status':'ACCESS_FAILED' if status!=200 else 'COMPETITION_RULE_DIAGNOSTIC','match_accepted':False}
 if status==200:report['integrity']=analyse(sections)
 report['privacy']='No junior player names or raw descriptions exported.'
 (out/'v56_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 print(json.dumps({'status':report['status'],'credited':report.get('integrity',{}).get('credited_balls')}))
if __name__=='__main__':main()
