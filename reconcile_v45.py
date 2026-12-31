"""V4.5 staged diagnostic; never certifies matches without verified identities and totals."""
import argparse,json,re
from pathlib import Path
from collections import defaultdict
from playwright.sync_api import sync_playwright
URL='https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north'
WICKET=re.compile(r'Out!\s*(Run Out|Caught|Bowled|LBW|Stumped)\.\s*(.*?)\s+to\s+(.*?)\s*:\s*(.*?)\s+dismissed',re.I|re.S)
PAIR=re.compile(r'^(.+?)\s+to\s+(.+?)\s*:\s*(.+)$',re.I)
def fetch(page,tab):
    r=page.goto(URL+'?tab='+tab,wait_until='domcontentloaded',timeout=45000)
    page.wait_for_timeout(3000)
    return r.status if r else None
def extract_rows(page):
    return page.evaluate('''() => [...document.querySelectorAll('article')].filter(a=>a.querySelector('ul > li')).reverse().flatMap(a=>[...a.querySelectorAll('ul > li')].reverse().map(li=>({text:li.innerText||'',label:[...li.querySelectorAll('span')].map(x=>(x.textContent||'').trim()).find(x=>/^\\d{1,3}[.]\\d{1,2}$/.test(x))||null})).filter(x=>x.label))''')
def tables(page):
    return page.evaluate('''() => [...document.querySelectorAll('table')].map(t=>[...t.querySelectorAll('tr')].map(r=>[...r.querySelectorAll('th,td')].map(c=>(c.innerText||'').trim())))''')
def identity(text):
    m=WICKET.search(text)
    if m:
        detail=m.group(4).strip();sc=re.fullmatch(r'(\d+)\s+runs?\s*,\s*(.+)',detail,re.I)
        return (m.group(2).strip(),m.group(3).strip(),sc.group(2).strip() if sc else detail, int(sc.group(1)) if sc else None)
    for line in text.splitlines():
        m=PAIR.fullmatch(line.strip())
        if m:return (m.group(1).strip(),m.group(2).strip(),None,None)
    return None
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--stage',choices='ABCD',default='A');args=ap.parse_args()
    out=Path('output');out.mkdir(exist_ok=True)
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True);page=browser.new_page()
            try:
                status=fetch(page,'ball-by-ball');rows=extract_rows(page) if status==200 else []
                ss=None;ts=[]
                if args.stage in 'BCD':
                    ss=fetch(page,'scorecard');ts=tables(page) if ss==200 else []
            finally:browser.close()
        report={'stage':args.stage,'http_status':{'ball_by_ball':status,'scorecard':ss},'status':'ACCESS_FAILED' if status!=200 or (args.stage in 'BCD' and ss!=200) else 'DIAGNOSTIC_ONLY'}
        if report['status']=='ACCESS_FAILED':
            report['validation']='NOT_RUN_SOURCE_UNAVAILABLE'
        else:
            ids=[identity(x['text']) for x in rows]
            report['A_player_matching']={'delivery_rows':len(rows),'matched_pair_rows':sum(x is not None for x in ids),'distinct_bowler_strings':len({x[0] for x in ids if x}),'distinct_striker_strings':len({x[1] for x in ids if x}),'stable_player_ids_verified':False,'innings_verified':False}
            if args.stage in 'BCD':report['B_scorecard']={'tables':len(ts),'row_counts':[len(t) for t in ts],'headers':[t[0] if t else [] for t in ts],'player_rows_mapped':False}
            if args.stage in 'CD':
                unknown=sum(x is not None and x[2] is not None and x[3] is None for x in ids)
                report['C_batting']={'runout_events_with_unknown_runs':unknown,'individual_batting_reconciled':False,'balls_faced_reconciled':False}
            if args.stage=='D':report['D_acceptance']={'passed':False,'batting_reconciled':False,'bowling_reconciled':False,'innings_reconciled':False,'reason':'Stable player identities, innings segmentation and numerical scorecard mapping remain unverified.'}
        report['privacy']='No player names or raw scorecards exported.'
        (out/f'v45_stage_{args.stage}.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        print(json.dumps({'stage':args.stage,'status':report['status']},indent=2))
    except Exception as e:
        (out/f'v45_stage_{args.stage}.json').write_text(json.dumps({'error':type(e).__name__,'detail':str(e)[:160]}),encoding='utf-8');raise
if __name__=='__main__':main()
