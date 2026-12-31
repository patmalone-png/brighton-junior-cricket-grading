"""V5.4: delivery-integrity diagnostics by over, preserving repeated labels."""
import json,re
from collections import defaultdict
from pathlib import Path
from playwright.sync_api import sync_playwright
URL='https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north?tab=ball-by-ball'
PAIR=re.compile(r'\bto\b.+?:\s*(.+)',re.I)
WICKET=re.compile(r'Out!\s*(Run Out|Caught|Bowled|LBW|Stumped)\.',re.I)
def classify(text):
    if WICKET.search(text):return 'LEGAL_PROVISIONAL'
    for line in text.splitlines():
        m=PAIR.search(line)
        if not m:continue
        token=re.sub(r'\s+','',m.group(1).lower())
        if re.fullmatch(r'\d+wd',token):return 'WIDE'
        if re.fullmatch(r'\d+nb',token) or re.fullmatch(r'\d+runs?,1nb',token):return 'NO_BALL'
        if token in ('norun','dotball') or re.fullmatch(r'\d+(runs?|b|lb)',token):return 'LEGAL'
        return 'UNKNOWN'
    return 'UNKNOWN'
def analyse(sections):
    overs=[];seen=set()
    for section in sections:
        labels=[r['label'] for r in section['rows']]
        prefixes={int(x.split('.')[0]) for x in labels}
        counts={'LEGAL':0,'LEGAL_PROVISIONAL':0,'WIDE':0,'NO_BALL':0,'UNKNOWN':0}
        for row in section['rows']:counts[classify(row['text'])]+=1
        legal=counts['LEGAL']+counts['LEGAL_PROVISIONAL']
        overs.append({'section_index':section['index'],'over_reference':next(iter(prefixes)) if len(prefixes)==1 else None,
          'delivery_attempts':len(labels),'legal_deliveries':legal,'wides':counts['WIDE'],'no_balls':counts['NO_BALL'],
          'unknown':counts['UNKNOWN'],'labels':labels,'complete_six_legal':legal==6 and counts['UNKNOWN']==0})
    return {'over_sections':len(overs),'attempts':sum(o['delivery_attempts'] for o in overs),
      'legal_deliveries':sum(o['legal_deliveries'] for o in overs),'unknown':sum(o['unknown'] for o in overs),
      'problem_overs':[o for o in overs if not o['complete_six_legal']],
      'overs':overs,'full_20_over_target_met':len(overs)==20 and all(o['complete_six_legal'] for o in overs)}
def main():
    out=Path('output');out.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True);page=browser.new_page()
        try:
            r=page.goto(URL,wait_until='domcontentloaded',timeout=45000);page.wait_for_timeout(3500)
            status=r.status if r else None
            sections=page.evaluate('''() => [...document.querySelectorAll('article')].map((a,i)=>({index:i,rows:[...a.querySelectorAll('ul > li')].map(li=>{const label=[...li.querySelectorAll('span')].map(s=>(s.textContent||'').trim()).find(s=>/^\\d{1,3}[.]\\d{1,2}$/.test(s));return label?{label,text:li.innerText||''}:null}).filter(Boolean)})).filter(a=>a.rows.length)''') if status==200 else []
        finally:browser.close()
    report={'http_status':status,'status':'ACCESS_FAILED' if status!=200 else 'DELIVERY_INTEGRITY_DIAGNOSTIC'}
    if status==200:report['integrity']=analyse(sections)
    report['privacy']='No junior player names or raw event descriptions exported.'
    (out/'v54_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({'status':report['status'],'legal':report.get('integrity',{}).get('legal_deliveries')}))
if __name__=='__main__':main()
