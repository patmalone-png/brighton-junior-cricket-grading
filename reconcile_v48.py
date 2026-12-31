"""V4.8 Play Cricket batting reconciliation with duck and run-out rules."""
import json,re
from pathlib import Path
from collections import defaultdict
from playwright.sync_api import sync_playwright
URL='https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north'
WICKET=re.compile(r'Out!\s*(Run Out|Caught|Bowled|LBW|Stumped)\.\s*(.*?)\s+to\s+(.*?)\s*:\s*(.*?)\s+dismissed',re.I|re.S)
PAIR=re.compile(r'^(.+?)\s+to\s+(.+?)\s*:\s*(.+)$',re.I)
def key(s):
    p=re.sub(r'[^a-z ]','',s.casefold()).split()
    return (p[0][0],p[-1]) if len(p)>1 else None
def score_value(s):
    t=s.strip().replace('*','')
    if t.isdigit():return int(t)
    if '🦆' in t or 'duck' in t.casefold() or t in ('♟','♟️'):return 0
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
        x=re.fullmatch(r'(\d+)runs?(?:,1nb)?',t)
        if x:return m.group(2),int(x.group(1))
        if re.fullmatch(r'\d+(?:wd|nb|b|lb)',t):return m.group(2),0
        return m.group(2),None
    return None,None
def compare(deliveries,table):
    groups=defaultdict(lambda:{'runs':0,'unknown':0})
    for text in deliveries:
        name,runs=parse(text)
        if not name:continue
        g=groups[key(name)]
        if runs is None:g['unknown']+=1
        else:g['runs']+=runs
    official=defaultdict(list)
    for row in table[1:]:
        if len(row)<4:continue
        n=row[0].strip();v=score_value(row[2]);
        if n and v is not None:official[key(n)].append(v)
    result=[]
    for k,g in groups.items():
        options=official.get(k,[])
        if len(options)!=1:result.append({'match':'AMBIGUOUS','known_runs':g['runs'],'published':None,'difference':None});continue
        published=options[0]
        difference=g['runs']-published if not g['unknown'] else None
        result.append({'match':'PROVISIONAL','known_runs':g['runs'],'published':published,'difference':difference,'unknown_events':g['unknown']})
    return {'compared':len(result),'exact':sum(x.get('difference')==0 for x in result),'comparisons':result,'fully_verified':False}
def main():
    out=Path('output');out.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True);page=browser.new_page()
        try:
            r=page.goto(URL+'?tab=ball-by-ball',wait_until='domcontentloaded',timeout=45000);page.wait_for_timeout(3000)
            b=r.status if r else None
            balls=page.evaluate('''() => [...document.querySelectorAll('article ul > li')].map(x=>x.innerText||'')''') if b==200 else []
            r=page.goto(URL+'?tab=scorecard',wait_until='domcontentloaded',timeout=45000);page.wait_for_timeout(3000)
            s=r.status if r else None
            tables=page.evaluate('''() => [...document.querySelectorAll('table')].map(t=>[...t.querySelectorAll('tr')].map(r=>[...r.querySelectorAll('th,td')].map(c=>(c.innerText||'').trim())))''') if s==200 else []
        finally:browser.close()
    report={'http_status':{'ball_by_ball':b,'scorecard':s},'status':'ACCESS_FAILED' if b!=200 or s!=200 else 'PROVISIONAL_COMPARISON','match_accepted':False}
    if report['status']!='ACCESS_FAILED':report['batting']=compare(balls,tables[0] if tables else [])
    report['privacy']='No player names or raw delivery text exported.'
    (out/'v48_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({'status':report['status'],'exact':report.get('batting',{}).get('exact',0)}))
if __name__=='__main__':main()
