"""Read-only Play Cricket V3.5 over-event extraction, privacy-safe public report."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from parser_v35 import build

URL='https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north?tab=ball-by-ball'

def get_rows(page):
    # One row per LI, including repeated 19.5/19.6 references.
    return page.evaluate('''() => {
      const result=[];
      for(const li of document.querySelectorAll('article ul > li')) {
        const labels=[...li.querySelectorAll('span')].map(x=>(x.textContent||'').trim())
          .filter(x=>/^19[.][0-9]{1,2}$/.test(x));
        if(!labels.length) continue;
        result.push({label:labels[0],text:li.innerText||''});
      }
      return result;
    }''')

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
        parsed=build(rows)
        report={'http_status':response.status if response else None,
                'over_reference':19,
                'actual_deliveries':parsed['actual_deliveries'],
                'legal_deliveries':parsed['legal_deliveries'],
                'event_type_counts':parsed['counts'],
                'calculated_runs':parsed['total_runs'],
                'all_classified':parsed['all_classified'],
                'acceptance_passed':parsed['pass_expected_over'],
                'events':[{'sequence':e['sequence'],'label':e['label'],'type':e['type'],
                           'runs':e['runs'],'legal':e['legal']} for e in parsed['events']],
                'expected':{'actual_deliveries':8,'legal_deliveries':6,'wides':1,'no_balls':1,'runs':4},
                'limitation':'No player names exported; only one over is tested. Runs on a wicket/complex extras remain unverified.'}
        (out/'v35_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        print(json.dumps(report,indent=2))
    except Exception as exc:
        (out/'v35_report.json').write_text(json.dumps({'error':type(exc).__name__,'detail':str(exc)[:180]}),encoding='utf-8')
        raise

if __name__=='__main__':main()
