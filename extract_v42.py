"""Version 4.2 live wicket headline test; report excludes names and raw descriptions."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from parser_v42 import summarise

URL='https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north?tab=ball-by-ball'
TARGET=['1.6','6.2','9.1']

def get_rows(page):
    return page.evaluate('''() => [...document.querySelectorAll('article')].filter(a=>a.querySelector('ul > li')).reverse()
      .flatMap(a=>[...a.querySelectorAll('ul > li')].reverse().map(li=>{
        const labels=[...li.querySelectorAll('span')].map(x=>(x.textContent||'').trim())
          .filter(x=>/^\\d{1,3}[.]\\d{1,2}$/.test(x));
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
                rows=get_rows(page) if response and response.status==200 else []
            finally:browser.close()
        data=summarise(rows)
        target_events=[x for x in data['events'] if x['label'] in TARGET]
        unresolved_labels={x['label'] for x in data['unresolved']}
        report={'http_status':response.status if response else None,
                'delivery_rows':data['delivery_rows'],'classified_events':data['mapped'],
                'unresolved_events':data['unresolved'],
                'events_with_unknown_runs':data['events_with_unknown_runs'],
                'provisional_known_runs':data['provisional_runs'],
                'provisional_legal_deliveries':data['provisional_legal_deliveries'],
                'provisional_bowler_wickets':data['provisional_bowler_wickets'],
                'wicket_checks':[{'label':x['label'],'dismissal':x['dismissal'],
                                  'bowler_wicket':x['bowler_wicket'],
                                  'runs_known':x['team_runs'] is not None,
                                  'confidence':x['confidence']} for x in target_events],
                'all_three_wicket_labels_classified':all(label not in unresolved_labels for label in TARGET) and len(target_events)>=3,
                'validation':{'full_scorecard_reconciled':False,'innings_verified':False,
                              'player_identities_verified':False},
                'privacy':'No player names or batting-summary details exported.'}
        (out/'v42_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        print(json.dumps({'http_status':report['http_status'],'classified_events':report['classified_events'],
                          'unresolved_count':len(report['unresolved_events'])},indent=2))
    except Exception as exc:
        (out/'v42_report.json').write_text(json.dumps({'error':type(exc).__name__,'detail':str(exc)[:180]}),encoding='utf-8')
        raise

if __name__=='__main__':main()
