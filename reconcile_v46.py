"""V4.6 numerical reconciliation diagnostic. Never certifies partial data."""
import argparse,json,re
from pathlib import Path
from collections import defaultdict
from playwright.sync_api import sync_playwright
URL='https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north'
PAIR=re.compile(r'^(.+?)\s+to\s+(.+?)\s*:\s*(.+)$',re.I)
WICKET=re.compile(r'Out!\s*(Run Out|Caught|Bowled|LBW|Stumped)\.\s*(.*?)\s+to\s+(.*?)\s*:\s*(.*?)\s+dismissed',re.I|re.S)
def capture(page,tab):
    r=page.goto(URL+'?tab='+tab,wait_until='domcontentloaded',timeout=45000);page.wait_for_timeout(3200)
    return r.status if r else None
def rows(page):
    return page.evaluate('''() => [...document.querySelectorAll('article')].filter(a=>a.querySelector('ul > li')).reverse().flatMap(a=>[...a.querySelectorAll('ul > li')].reverse().map(li=>({text:li.innerText||'',label:[...li.querySelectorAll('span')].map(x=>(x.textContent||'').trim()).find(x=>/^\\d{1,3}[.]\\d{1,2}$/.test(x))||null})).filter(x=>x.label))''')
def tables(page):
    return page.evaluate('''() => [...document.querySelectorAll('table')].map(t=>[...t.querySelectorAll('tr')].map(tr=>[...tr.querySelectorAll('th,td')].map(c=>(c.innerText||'').trim())))''')
def norm(s):return ' '.join(s.casefold().split())
def parse(row):
    text=row['text'];m=WICKET.search(text)
    if m:
        d=m.group(4).strip();sc=re.fullmatch(r'(\d+)\s+runs?\s*,\s*(.+)',d,re.I)
        return {'bowler':m.group(2).strip(),'batter':m.group(3).strip(),'dismissed':sc.group(2).strip() if sc else d,
                'runs':int(sc.group(1)) if sc else (0 if m.group(1).lower()!='run out' else None),'wicket':m.group(1).upper()}
    for line in text.splitlines():
        m=PAIR.fullmatch(line.strip())
        if not m:continue
        desc=re.sub(r'\s+','',m.group(3).lower());runs=None
        if desc in ('norun','dotball'):runs=0
        elif re.fullmatch(r'\d+runs?',desc):runs=int(re.match(r'\d+',desc).group())
        elif re.fullmatch(r'\d+(wd|nb|b|lb)',desc):runs=0
        else:
            n=re.fullmatch(r'(\d+)runs?,1nb',desc)
            if n:runs=int(n.group(1))
        return {'bowler':m.group(1).strip(),'batter':m.group(2).strip(),'dismissed':None,'runs':runs,'wicket':None}
    return None
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--stage',choices='ABCD',default='A');a=ap.parse_args()
    out=Path('output');out.mkdir(exist_ok=True)
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True);page=browser.new_page()
            try:
                b=capture(page,'ball-by-ball');rr=rows(page) if b==200 else []
                s=None;tt=[]
                if a.stage in 'BCD':s=capture(page,'scorecard');tt=tables(page) if s==200 else []
            finally:browser.close()
        ok=b==200 and (a.stage=='A' or s==200)
        report={'stage':a.stage,'http_status':{'ball_by_ball':b,'scorecard':s},'status':'DIAGNOSTIC_ONLY' if ok else 'ACCESS_FAILED'}
        if ok:
            parsed=[parse(x) for x in rr]
            report['A_identity']={'delivery_rows':len(rr),'pair_rows':sum(x is not None for x in parsed),'stable_ids_verified':False,'innings_verified':False}
            if a.stage in 'BCD':report['B_scorecard']={'table_count':len(tt),'row_counts':[len(x) for x in tt],'player_rows_mapped':False}
            if a.stage in 'CD':
                grouped=defaultdict(lambda:{'known_runs':0,'unknown':0})
                for x in parsed:
                    if not x:continue
                    g=grouped[norm(x['batter'])]
                    if x['runs'] is None:g['unknown']+=1
                    else:g['known_runs']+=x['runs']
                report['C_batting_comparison']={'players_grouped_by_name':len(grouped),'known_batter_runs':sum(v['known_runs'] for v in grouped.values()),'unknown_run_events':sum(v['unknown'] for v in grouped.values()),'numeric_variances_available':False,'reason':'Scorecard player rows not matched to verified identities.'}
            if a.stage=='D':report['D_match_acceptance']={'passed':False,'batting_reconciled':False,'bowling_reconciled':False,'innings_reconciled':False,'reason':'Player row matching, innings identification, and complete bowling calculations are not implemented.'}
        else:report['validation']='NOT_RUN_SOURCE_UNAVAILABLE'
        report['privacy']='No names or raw scorecard values exported.'
        (out/f'v46_stage_{a.stage}.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        print(json.dumps({'stage':a.stage,'status':report['status']},indent=2))
    except Exception as e:
        (out/f'v46_stage_{a.stage}.json').write_text(json.dumps({'error':type(e).__name__,'detail':str(e)[:180]}),encoding='utf-8');raise
if __name__=='__main__':main()
