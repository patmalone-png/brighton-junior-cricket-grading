"""Brighton V5.5 competition-specific over completion, U12-U18."""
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
  # Source displays newest delivery first. Process chronologically.
  chronological=list(reversed(section['rows']))
  events=[kind(r['text']) for r in chronological]
  genuine=sum(x in ('LEGAL','LEGAL_PROVISIONAL') for x in events)
  unknown=events.count('UNKNOWN');attempts=len(events)
  final=ref==19
  deemed=(not final and attempts==8 and genuine==5 and events[-1] in ('WIDE','NO_BALL'))
  credited=genuine+int(deemed)
  complete=(credited==6 and unknown==0 and (final or attempts<=8))
  overs.append({'over_reference':ref,'section_index':section['index'],'attempts':attempts,
   'genuine_legal':genuine,'deemed_eighth_ball':int(deemed),'credited_balls':credited,
   'wides':events.count('WIDE'),'no_balls':events.count('NO_BALL'),'unknown':unknown,
   'last_delivery_type':events[-1] if events else None,'complete':complete,'labels':labels})
 return {'over_sections':len(overs),'attempts':sum(o['attempts'] for o in overs),
  'genuine_legal':sum(o['genuine_legal'] for o in overs),'deemed_eighth_balls':sum(o['deemed_eighth_ball'] for o in overs),
  'credited_balls':sum(o['credited_balls'] for o in overs),'problem_overs':[o for o in overs if not o['complete']],
  'overs':overs,'target_met':len(overs)==20 and all(o['complete'] for o in overs),
  'rule':'Overs 1-19: six credited balls or eight attempts; eighth wide/no-ball deemed credited if needed. Over 20: six genuinely legal deliveries.'}
def main():
 out=Path('output');out.mkdir(exist_ok=True)
 with sync_playwright() as p:
  browser=p.chromium.launch(headless=True);page=browser.new_page()
  try:
   r=page.goto(URL,wait_until='domcontentloaded',timeout=45000);page.wait_for_timeout(3500);status=r.status if r else None
   sections=page.evaluate('''() => [...document.querySelectorAll('article')].map((a,i)=>({index:i,rows:[...a.querySelectorAll('ul > li')].map(li=>{const label=[...li.querySelectorAll('span')].map(s=>(s.textContent||'').trim()).find(s=>/^\\d{1,3}[.]\\d{1,2}$/.test(s));return label?{label,text:li.innerText||''}:null}).filter(Boolean)})).filter(a=>a.rows.length)''') if status==200 else []
  finally:browser.close()
 report={'http_status':status,'status':'ACCESS_FAILED' if status!=200 else 'COMPETITION_RULE_DIAGNOSTIC'}
 if status==200:report['integrity']=analyse(sections)
 report['privacy']='No junior player names or raw descriptions exported.'
 (out/'v55_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 print(json.dumps({'status':report['status'],'credited':report.get('integrity',{}).get('credited_balls')}))
if __name__=='__main__':main()
