"""V4.7 actual numeric comparison for confidently matched scorecard rows.
Never claim verified player identities or full match reconciliation from names alone.
"""
import argparse,json,re
from pathlib import Path
from collections import defaultdict
from playwright.sync_api import sync_playwright
URL='https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north'
PAIR=re.compile(r'^(.+?)\s+to\s+(.+?)\s*:\s*(.+)$',re.I)
WICKET=re.compile(r'Out!\s*(Run Out|Caught|Bowled|LBW|Stumped)\.\s*(.*?)\s+to\s+(.*?)\s*:\s*(.*?)\s+dismissed',re.I|re.S)
def norm(s):return re.sub(r'[^a-z ]','',s.casefold()).strip()
def initials(s):
    p=norm(s).split();return (p[0][0],p[-1]) if len(p)>1 else None
def score_rows(table):
    result=[]
    for row in table[1:]:
        if len(row)<3:continue
        # Scorecard rows may contain blank or totals rows. Require numeric R.
        name=row[0].strip();m=re.search(r'\b\d+\b',row[2] if len(row)>2 else '')
        if name and m:result.append((name,int(m.group())))
    return result
def parse(text):
    w=WICKET.search(text)
    if w:
        d=w.group(4).strip();m=re.fullmatch(r'(\d+)\s+runs?\s*,\s*(.+)',d,re.I)
        return w.group(3).strip(),int(m.group(1)) if m else (None if w.group(1).lower()=='run out' else 0)
    for line in text.splitlines():
        m=PAIR.fullmatch(line.strip())
        if not m:continue
        desc=re.sub(r'\s+','',m.group(3).lower())
        if desc in ('norun','dotball'):return m.group(2).strip(),0
        n=re.fullmatch(r'(\d+)runs?(?:,1nb)?',desc)
        if n:return m.group(2).strip(),int(n.group(1))
        if re.fullmatch(r'\d+(?:wd|nb|b|lb)',desc):return m.group(2).strip(),0
        return m.group(2).strip(),None
    return None,None
def compare(deliveries,scorecard):
    groups=defaultdict(lambda:{'known':0,'unknown':0})
    for text in deliveries:
        name,runs=parse(text)
        if not name:continue
        g=groups[norm(name)]
        if runs is None:g['unknown']+=1
        else:g['known']+=runs
    official=score_rows(scorecard)
    # Match abbreviation only if unique on BOTH sides.
    comparisons=[];used=set()
    for short,g in groups.items():
        key=initials(short)
        options=[(i,n,r) for i,(n,r) in enumerate(official) if initials(n)==key]
        if len(options)!=1 or options[0][0] in used:
            comparisons.append({'match':'AMBIGUOUS_OR_MISSING','calculated_known_runs':g['known'],'unknown_events':g['unknown'],'published_runs':None,'difference':None})
            continue
        i,name,published=options[0];used.add(i)
        diff=g['known']-published if g['unknown']==0 else None
        comparisons.append({'match':'UNIQUE_INITIAL_SURNAME_PROVISIONAL','calculated_known_runs':g['known'],'unknown_events':g['unknown'],'published_runs':published,'difference':diff})
    return {'players_compared':len(comparisons),'unique_provisional_matches':sum(x['match'].startswith('UNIQUE') for x in comparisons),
            'unmatched_official_rows':len(official)-len(used),'comparisons':comparisons,
            'batting_runs_fully_reconciled':False,
            'note':'Initial/surname matching is provisional; no verified IDs, innings, balls-faced or bowling reconciliation.'}
def main():
    out=Path('output');out.mkdir(exist_ok=True)
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True);page=browser.new_page()
            try:
                r=page.goto(URL+'?tab=ball-by-ball',wait_until='domcontentloaded',timeout=45000);page.wait_for_timeout(3000)
                b=r.status if r else None
                deliveries=page.evaluate('''() => [...document.querySelectorAll('article ul > li')].map(x=>x.innerText||'')''') if b==200 else []
                r=page.goto(URL+'?tab=scorecard',wait_until='domcontentloaded',timeout=45000);page.wait_for_timeout(3000)
                s=r.status if r else None
                tables=page.evaluate('''() => [...document.querySelectorAll('table')].map(t=>[...t.querySelectorAll('tr')].map(r=>[...r.querySelectorAll('th,td')].map(c=>(c.innerText||'').trim())))''') if s==200 else []
            finally:browser.close()
        report={'http_status':{'ball_by_ball':b,'scorecard':s},'status':'ACCESS_FAILED' if b!=200 or s!=200 else 'NUMERIC_COMPARISON_PROVISIONAL'}
        if report['status']!='ACCESS_FAILED':
            report['batting']=compare(deliveries,tables[0] if tables else [])
            report['match_accepted']=False
        report['privacy']='No player names or raw delivery descriptions exported.'
        (out/'v47_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        print(json.dumps({'status':report['status'],'comparison_count':report.get('batting',{}).get('players_compared',0)},indent=2))
    except Exception as e:
        (out/'v47_report.json').write_text(json.dumps({'error':type(e).__name__,'detail':str(e)[:180]}),encoding='utf-8');raise
if __name__=='__main__':main()
