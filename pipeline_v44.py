"""V4.4 staged Play Cricket attribution and reconciliation diagnostics.
No identifiable junior data is exported from public GitHub Actions.
"""
import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from playwright.sync_api import sync_playwright

MATCH='https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north'
WICKET=re.compile(r'Out!\s*(Run Out|Caught|Bowled|LBW|Stumped|Hit Wicket)\.\s*(.*?)\s+to\s+(.*?)\s*:\s*(.*?)\s+dismissed',re.I|re.S)
PAIR=re.compile(r'^(.+?)\s+to\s+(.+?)\s*:\s*(.+)$',re.I)

def capture(page,tab):
    response=page.goto(MATCH+'?tab='+tab,wait_until='domcontentloaded',timeout=45000)
    page.wait_for_timeout(3500)
    return response.status if response else None

def deliveries(page):
    return page.evaluate('''() => [...document.querySelectorAll('article')].filter(a=>a.querySelector('ul > li')).reverse()
      .flatMap((a,ai)=>[...a.querySelectorAll('ul > li')].reverse().map(li=>{
        const labels=[...li.querySelectorAll('span')].map(x=>(x.textContent||'').trim())
          .filter(x=>/^\\d{1,3}[.]\\d{1,2}$/.test(x));
        return labels.length?{article:ai,label:labels[0],text:li.innerText||''}:null;
      }).filter(Boolean))''')

def scorecard_tables(page):
    return page.evaluate('''() => [...document.querySelectorAll('table')].map((t,i)=>({index:i,
      rows:[...t.querySelectorAll('tr')].map(tr=>[...tr.querySelectorAll('th,td')].map(c=>(c.innerText||'').trim()))
    }))''')

def identify(row):
    text=row['text'];m=WICKET.search(text)
    if m:
        bowler,striker,detail=m.group(2,3,4)
        scored=re.fullmatch(r'\s*(\d+)\s+runs?\s*,\s*(.+?)\s*',detail,re.I|re.S)
        dismissed=scored.group(2) if scored else detail.strip()
        runs=int(scored.group(1)) if scored else None
        return {'bowler':bowler.strip(),'striker':striker.strip(),'dismissed':dismissed.strip(),
                'dismissal':m.group(1).upper().replace(' ','_'),'batter_runs':runs,
                'identity_source':'wicket_headline'}
    lines=[x.strip() for x in text.splitlines() if x.strip()]
    for line in lines:
        m=PAIR.fullmatch(line)
        if m:
            bowler,striker,outcome=m.groups()
            return {'bowler':bowler.strip(),'striker':striker.strip(),'dismissed':None,
                    'dismissal':None,'outcome':outcome.strip(),'identity_source':'delivery_line'}
    return None

def classify_runs(identity):
    if identity is None:return None
    if identity['dismissal']:
        if identity['dismissal']=='RUN_OUT':return identity['batter_runs']
        return 0
    outcome=re.sub(r'\s+','',identity['outcome'].lower())
    if outcome in ('norun','dotball'):return 0
    if re.fullmatch(r'\d+runs?',outcome):return int(re.match(r'\d+',outcome).group())
    if re.fullmatch(r'\d+(wd|nb|b|lb)',outcome):return 0
    m=re.fullmatch(r'(\d+)runs?,1nb',outcome)
    if m:return int(m.group(1))
    return None

def stage_a(rows):
    identities=[identify(r) for r in rows]
    return {'delivery_rows':len(rows),'player_pair_rows':sum(x is not None for x in identities),
            'unmatched_labels':[r['label'] for r,x in zip(rows,identities) if x is None],
            'distinct_bowler_name_strings':len({x['bowler'] for x in identities if x}),
            'distinct_striker_name_strings':len({x['striker'] for x in identities if x}),
            'distinct_dismissed_name_strings':len({x['dismissed'] for x in identities if x and x['dismissed']}),
            'player_ids_verified':False,'innings_verified':False,
            'reason':'Name strings are not unique stable player IDs; innings boundaries not verified.'},identities

def stage_b(tables):
    return {'table_count':len(tables),'table_row_counts':[len(t['rows']) for t in tables],
            'header_signatures':[t['rows'][0] if t['rows'] else [] for t in tables],
            'scorecard_player_rows_mapped':False,
            'reason':'Table structure discovered; batting and bowling column mappings require verification.'}

def stage_c(rows,identities,tables):
    # Aggregate only identifiable simple batting runs; no player names exported.
    batting=defaultdict(lambda:{'known_runs':0,'unknown_events':0,'delivery_events':0})
    for ident in identities:
        if not ident:continue
        bucket=batting[ident['striker']];bucket['delivery_events']+=1
        runs=classify_runs(ident)
        if runs is None:bucket['unknown_events']+=1
        else:bucket['known_runs']+=runs
    unknown=sum(x['unknown_events'] for x in batting.values())
    return {'provisional_batters_aggregated':len(batting),
            'known_batter_runs':sum(x['known_runs'] for x in batting.values()),
            'batting_events_with_unknown_runs':unknown,
            'innings_verified':False,'player_ids_verified':False,
            'batting_reconciled':False,'bowling_reconciled':False,
            'scorecard_reconciled':False,
            'blocking_gaps':['Verified innings identity','Stable player IDs','Complete scoring for ambiguous events',
                             'Verified scorecard column mapping and totals'],
            'policy':'Do not import this match into grading records until all checks pass.'}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--stage',choices=['A','B','C'],default='A');args=ap.parse_args()
    out=Path('output');out.mkdir(exist_ok=True)
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True)
            page=browser.new_page(viewport={'width':1440,'height':900})
            try:
                ball_status=capture(page,'ball-by-ball')
                rows=deliveries(page) if ball_status==200 else []
                score_status=None;tables=[]
                if args.stage in ('B','C'):
                    score_status=capture(page,'scorecard')
                    if score_status==200:tables=scorecard_tables(page)
            finally:browser.close()
        a,identities=stage_a(rows)
        report={'stage':args.stage,'http_status':{'ball_by_ball':ball_status,'scorecard':score_status},
                'attribution':a,'privacy':'No player names or raw scorecard rows exported.'}
        if args.stage in ('B','C'):report['scorecard_structure']=stage_b(tables)
        if args.stage=='C':report['reconciliation']=stage_c(rows,identities,tables)
        (out/f'v44_stage_{args.stage}.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        print(json.dumps({'stage':args.stage,'delivery_rows':len(rows),'player_pair_rows':a['player_pair_rows']},indent=2))
    except Exception as exc:
        (out/f'v44_stage_{args.stage}.json').write_text(json.dumps({'error':type(exc).__name__,'detail':str(exc)[:180]}),encoding='utf-8')
        raise
if __name__=='__main__':main()
