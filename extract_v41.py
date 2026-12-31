"""V4.1: inspect all public Play Cricket ball-by-ball rows; export no names."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from parser_v41 import summarise

URL='https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north?tab=ball-by-ball'
PRIOR_UNRESOLVED=['1.2','1.3','1.6','6.2','9.1','10.3','11.5','13.3','14.4','16.5','17.2','18.2','18.4']

def read_rows(page):
    return page.evaluate('''() => {
      const articles=[...document.querySelectorAll('article')].filter(a=>a.querySelector('ul > li'));
      return articles.reverse().flatMap(a=>[...a.querySelectorAll('ul > li')].reverse().map(li=>{
        const labels=[...li.querySelectorAll('span')].map(x=>(x.textContent||'').trim())
          .filter(x=>/^\\d{1,3}[.]\\d{1,2}$/.test(x));
        return labels.length?{label:labels[0],text:li.innerText||''}:null;
      }).filter(Boolean));
    }''')

def main():
    out=Path('output');out.mkdir(exist_ok=True)
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True)
            page=browser.new_page(viewport={'width':1440,'height':900})
            try:
                response=page.goto(URL,wait_until='domcontentloaded',timeout=45000)
                page.wait_for_timeout(3500)
                rows=read_rows(page) if response and response.status==200 else []
            finally:browser.close()
        data=summarise(rows)
        remaining={x['label'] for x in data['unresolved']}
        prior={label:{'resolved_in_v41':label not in remaining,
                      'note':'Based on matching delivery label; duplicated labels require event-level review.'}
               for label in PRIOR_UNRESOLVED}
        report={'http_status':response.status if response else None,
                'delivery_rows':data['delivery_rows'],'mapped':data['mapped'],
                'unresolved':data['unresolved'],'classification_counts':data['classification_counts'],
                'provisional_runs':data['provisional_runs'],
                'provisional_legal_deliveries':data['provisional_legal_deliveries'],
                'provisional_bowler_wickets':data['provisional_bowler_wickets'],
                'prior_13_delivery_check':prior,
                'validation':{'scorecard_reconciled':False,'innings_verified':False,
                              'player_attribution_verified':False},
                'privacy':'No player names or raw descriptions exported.'}
        (out/'v41_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        print(json.dumps({'http_status':report['http_status'],'mapped':report['mapped'],
                          'unresolved_count':len(report['unresolved'])},indent=2))
    except Exception as exc:
        (out/'v41_report.json').write_text(json.dumps({'error':type(exc).__name__,'detail':str(exc)[:160]}),encoding='utf-8')
        raise

if __name__=='__main__':main()
