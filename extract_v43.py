"""V4.3 live test. Names are processed transiently, not exported."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from parser_v43 import summarise
URL='https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north?tab=ball-by-ball'

def rows_from_page(page):
    return page.evaluate('''() => [...document.querySelectorAll('article')].filter(a=>a.querySelector('ul > li')).reverse()
      .flatMap(a=>[...a.querySelectorAll('ul > li')].reverse().map(li=>{
        const labels=[...li.querySelectorAll('span')].map(s=>(s.textContent||'').trim())
          .filter(s=>/^\\d{1,3}[.]\\d{1,2}$/.test(s));
        return labels.length?{label:labels[0],text:li.innerText||''}:null;
      }).filter(Boolean))''')

def main():
    out=Path('output');out.mkdir(exist_ok=True)
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True)
            page=browser.new_page(viewport={'width':1440,'height':900})
            try:
                response=page.goto(URL,wait_until='domcontentloaded',timeout=45000)
                page.wait_for_timeout(3500)
                rows=rows_from_page(page) if response and response.status==200 else []
            finally:browser.close()
        data=summarise(rows)
        checks=[]
        for label in ('1.6','6.2','9.1'):
            matching=[e for e in data['events'] if e['label']==label and e['dismissal']]
            checks.append({'label':label,'found':bool(matching),'dismissal':matching[0]['dismissal'] if matching else None,
                           'striker_is_dismissed':matching[0]['dismissed_is_striker'] if matching else None,
                           'batter_runs':matching[0]['batter_runs'] if matching else None,
                           'team_runs_known':matching[0]['team_runs'] is not None if matching else False,
                           'bowler_wicket':matching[0]['bowler_wicket'] if matching else None})
        report={'http_status':response.status if response else None,'delivery_rows':data['detected'],
                'classified':data['classified'],'unresolved':data['unresolved'],
                'known_team_runs':data['known_team_runs'],'unknown_run_events':data['unknown_run_events'],
                'known_legal_deliveries':data['legal_deliveries_known'],
                'bowler_wickets':data['bowler_wickets'],'dismissal_types':data['dismissal_types'],
                'target_wicket_checks':checks,
                'validation':{'innings_verified':False,'player_ids_verified':False,'scorecard_reconciled':False},
                'privacy':'No player names or raw event descriptions exported.'}
        (out/'v43_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        print(json.dumps({'http_status':report['http_status'],'classified':report['classified'],
                          'unresolved_count':len(report['unresolved'])},indent=2))
    except Exception as exc:
        (out/'v43_report.json').write_text(json.dumps({'error':type(exc).__name__,'detail':str(exc)[:180]}),encoding='utf-8')
        raise
if __name__=='__main__':main()
