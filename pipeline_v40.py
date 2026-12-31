"""Brighton V4.0 staged, conservative Play Cricket match extraction.

Stages A-D are diagnostics; never claim full reconciliation without all data.
Public Actions artifacts contain aggregate counts, not junior player identities.
"""
import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from playwright.sync_api import sync_playwright
from delivery_model import Delivery,Call,Contact

MATCH='https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north'
MATCH_ID='8f0cebd1-bf76-4e66-84a6-16253dc4d68a'

def capture(page,tab):
    response=page.goto(MATCH+'?tab='+tab,wait_until='domcontentloaded',timeout=45000)
    page.wait_for_timeout(3500)
    return response.status if response else None

def dom_over_rows(page):
    # Each article is a distinct over section. No raw names leave this process.
    return page.evaluate('''() => [...document.querySelectorAll('article')].map((article,ai)=>{
      const heading=(article.querySelector('h3')?.innerText||'').trim();
      const rows=[...article.querySelectorAll('ul > li')].map((li,ri)=>{
        const labels=[...li.querySelectorAll('span')].map(x=>(x.textContent||'').trim())
          .filter(x=>/^\\d{1,3}[.]\\d{1,2}$/.test(x));
        return {index:ri,label:labels[0]||null,text:li.innerText||''};
      }).filter(r=>r.label);
      return {article_index:ai,heading,rows};
    }).filter(a=>a.rows.length)''')

def parse_simple(row,seq,innings_id):
    label=row['label']; text=row['text']
    lines=[x.strip() for x in text.splitlines() if x.strip() and x.strip()!=label]
    pairs=[x for x in lines if re.search(r'\bto\b',x,re.I)]
    if len(pairs)!=1: return None,'player_pair_not_unique'
    pair=re.match(r'^(.+?)\s+to\s+(.+?)\s*:\s*(.+)$',pairs[0],re.I)
    if not pair: return None,'player_pair_format_unknown'
    bowler,batter,outcome=pair.groups()
    token=re.sub(r'\s+','',outcome.lower())
    kw={'match_id':MATCH_ID,'innings_id':innings_id,'event_sequence':seq,'ball_label':label,'confidence':'PROVISIONAL'}
    if token in ('norun','dotball'):
        d=Delivery(**kw,call=Call.LEGAL,contact=Contact.NONE)
    elif re.fullmatch(r'\d+wd',token):
        d=Delivery(**kw,call=Call.WIDE,contact=Contact.NONE,wide_extras=int(token[:-2]))
    elif re.fullmatch(r'1nb',token):
        d=Delivery(**kw,call=Call.NO_BALL,contact=Contact.UNKNOWN,no_ball_extras=1)
    elif re.fullmatch(r'\d+runs?',token):
        d=Delivery(**kw,call=Call.LEGAL,contact=Contact.BAT,batter_runs=int(re.match(r'\d+',token).group()))
    else:
        return None,'complex_or_unknown_outcome'
    if d.validate(): return None,'model_validation_failed'
    return (d,bowler.strip(),batter.strip()),None

def extract_articles(articles):
    parsed=[]; issues=[]; over_info=[]; seq=0
    # Page typically shows latest over first. Reverse over and row ordering.
    for article in reversed(articles):
        heading=article['heading']
        # Innings separation cannot be inferred from a repeated over number alone.
        innings_id='UNVERIFIED'
        rows=list(reversed(article['rows']))
        over_info.append({'heading':heading,'article_index':article['article_index'],'event_rows':len(rows)})
        for row in rows:
            seq+=1
            result,error=parse_simple(row,seq,innings_id)
            if error:
                issues.append({'event_sequence':seq,'label':row['label'],'reason':error})
            else:
                parsed.append(result)
    return parsed,issues,over_info,seq

def scorecard_shape(page):
    return page.evaluate('''() => [...document.querySelectorAll('table')].map(t=>({
      headers:[...t.querySelectorAll('thead th')].map(x=>(x.innerText||'').trim()),
      rows:t.querySelectorAll('tbody tr').length
    }))''')

def report(stage,status,articles,parsed,issues,over_info,raw_count,score_status=None,shape=None):
    calls=Counter(item[0].call.value for item in parsed)
    run_total=sum(item[0].total_runs for item in parsed)
    legal=sum(item[0].legal_delivery for item in parsed)
    base={'stage':stage,'http_status':status,'over_sections':len(articles),
          'over_structure':[{'article_index':o['article_index'],'heading_detected':bool(o['heading']),
                             'event_rows':o['event_rows']} for o in over_info],
          'delivery_rows_detected':raw_count,'events_mapped':len(parsed),
          'unresolved_events':issues,'delivery_call_counts':dict(calls),
          'provisional_runs_from_mapped_events':run_total,
          'provisional_legal_deliveries':legal,
          'privacy':'No player names or raw event descriptions in this report.'}
    if stage in ('B','C','D'):
        base['innings']={'status':'UNVERIFIED','reason':'No reliable innings boundary identified from over article structure alone.',
                         'player_pair_rows':len(parsed),'player_identifiers_verified':False}
    if stage in ('C','D'):
        # In-memory names are used only to count distinct spellings; no personal details exported.
        bowlers=Counter(b for _,b,_ in parsed);batters=Counter(b for _,_,b in parsed)
        base['provisional_aggregation']={'unique_bowler_name_strings':len(bowlers),
                 'unique_batter_name_strings':len(batters),
                 'total_batter_runs_from_mapped_events':sum(x.batter_runs for x,_,_ in parsed),
                 'total_wides_from_mapped_events':sum(x.wide_extras for x,_,_ in parsed),
                 'total_no_balls_from_mapped_events':sum(x.no_ball_extras for x,_,_ in parsed),
                 'player_level_export_enabled':False}
    if stage=='D':
        base['scorecard']={'http_status':score_status,'tables':shape or []}
        base['reconciliation']={'passed':False,'status':'NOT_VERIFIED',
          'reasons':['Innings boundary unverified','Complex events unresolved or untested',
                     'Scorecard player rows not mapped to verified identities'],
          'policy':'Do not accept match into grading database until innings, players and all totals reconcile.'}
    return base

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--stage',choices=list('ABCD'),default='A');args=ap.parse_args()
    out=Path('output');out.mkdir(exist_ok=True)
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True)
            page=browser.new_page(viewport={'width':1440,'height':900})
            try:
                status=capture(page,'ball-by-ball')
                articles=dom_over_rows(page) if status==200 else []
                parsed,issues,over_info,raw_count=extract_articles(articles)
                score_status=None;shape=None
                if args.stage=='D':
                    score_status=capture(page,'scorecard')
                    shape=scorecard_shape(page) if score_status==200 else []
            finally:
                browser.close()
        data=report(args.stage,status,articles,parsed,issues,over_info,raw_count,score_status,shape)
        (out/f'v40_stage_{args.stage}.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
        print(json.dumps({'stage':args.stage,'http_status':status,'delivery_rows_detected':raw_count,
                          'events_mapped':len(parsed),'unresolved':len(issues)},indent=2))
    except Exception as exc:
        (out/f'v40_stage_{args.stage}.json').write_text(json.dumps({'error':type(exc).__name__,'detail':str(exc)[:160]}),encoding='utf-8')
        raise

if __name__=='__main__':main()
