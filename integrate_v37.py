"""V3.7: map public Play Cricket LI events into V3.6 Delivery records.

Only unambiguous simple events are accepted. Unknowns remain unresolved.
"""
import json
import re
from collections import Counter
from pathlib import Path
from playwright.sync_api import sync_playwright
from delivery_model import Delivery, Call, Contact

URL='https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north?tab=ball-by-ball'
MATCH_ID='8f0cebd1-bf76-4e66-84a6-16253dc4d68a'
OVER=19

def get_rows(page):
    return page.evaluate('''() => {
      const rows=[];
      for(const li of document.querySelectorAll('article ul > li')) {
        const labels=[...li.querySelectorAll('span')].map(s=>(s.textContent||'').trim()).filter(x=>/^19[.][0-9]{1,2}$/.test(x));
        if(labels.length) rows.push({label:labels[0],text:li.innerText||''});
      }
      return rows;
    }''')

def parse_row(row,sequence):
    """Return a verified model instance or a reason, never guess missing fields."""
    label=row['label']
    lines=[s.strip() for s in row['text'].splitlines() if s.strip() and s.strip()!=label]
    pair=[s for s in lines if re.search(r'\bto\b',s,re.I)]
    if len(pair)!=1:
        return None,'player_pair_not_unique'
    # Require a terminal colon followed by a single compact scoring description.
    match=re.search(r':\s*(No Run|Dot Ball|\d+\s*runs?|\d+\s*(?:wd|nb))\s*$',pair[0],re.I)
    if not match:
        return None,'unsupported_or_ambiguous_scoring_description'
    token=re.sub(r'\s+','',match.group(1).lower())
    base={'match_id':MATCH_ID,'innings_id':'unverified_innings_1',
          'event_sequence':sequence,'ball_label':label,'confidence':'PROVISIONAL'}
    if token in ('norun','dotball'):
        obj=Delivery(**base,call=Call.LEGAL,contact=Contact.NONE)
    elif token.endswith('wd'):
        obj=Delivery(**base,call=Call.WIDE,contact=Contact.NONE,wide_extras=int(token[:-2]))
    elif token.endswith('nb'):
        obj=Delivery(**base,call=Call.NO_BALL,contact=Contact.UNKNOWN,no_ball_extras=int(token[:-2]))
    else:
        m=re.fullmatch(r'(\d+)runs?',token)
        if not m:
            return None,'unhandled_token'
        obj=Delivery(**base,call=Call.LEGAL,contact=Contact.BAT,batter_runs=int(m.group(1)))
    errors=obj.validate()
    return (None,'model_validation_failed:'+','.join(errors)) if errors else (obj,None)

def process(rows):
    accepted=[]; rejected=[]
    for seq,row in enumerate(reversed(rows),1):
        obj,reason=parse_row(row,seq)
        if obj:
            accepted.append(obj)
        else:
            rejected.append({'sequence':seq,'label':row['label'],'reason':reason})
    counts=Counter(x.call.value for x in accepted)
    actual=len(rows); legal=sum(x.legal_delivery for x in accepted)
    runs=sum(x.total_runs for x in accepted)
    # Screenshot expected 8 attempts, 6 legal balls, 4 runs, 1 wide, 1 no-ball.
    passed=(actual==8 and len(accepted)==8 and legal==6 and runs==4 and
            counts['WIDE']==1 and counts['NO_BALL']==1)
    return {'actual_delivery_rows':actual,'accepted_events':len(accepted),
            'unresolved_events':rejected,'legal_deliveries':legal,
            'total_runs':runs,'delivery_calls':dict(counts),
            'one_over_acceptance_passed':passed,
            'events':[{'sequence':x.event_sequence,'label':x.ball_label,'call':x.call.value,
                       'batter_runs':x.batter_runs,'wide_extras':x.wide_extras,
                       'no_ball_extras':x.no_ball_extras,'total_runs':x.total_runs,
                       'legal':x.legal_delivery,'confidence':x.confidence} for x in accepted],
            'scope':'Single-over integration only; innings and player identity not yet verified.'}

def main():
    out=Path('output');out.mkdir(exist_ok=True)
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True)
            page=browser.new_page(viewport={'width':1440,'height':900})
            try:
                response=page.goto(URL,wait_until='domcontentloaded',timeout=40000)
                page.wait_for_timeout(3500)
                rows=get_rows(page)
            finally:
                browser.close()
        report={'http_status':response.status if response else None,'integration':process(rows),
                'privacy':'No player names or raw event descriptions exported.'}
        (out/'v37_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        print(json.dumps(report,indent=2))
    except Exception as exc:
        (out/'v37_report.json').write_text(json.dumps({'error':type(exc).__name__,'detail':str(exc)[:180]}),encoding='utf-8')
        raise

if __name__=='__main__':main()
