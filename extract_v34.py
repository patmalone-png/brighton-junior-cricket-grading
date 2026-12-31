"""Play Cricket V3.4: isolate each delivery within its own LI, no cross-row text."""
import json
import re
from collections import Counter
from pathlib import Path
from playwright.sync_api import sync_playwright

URL = 'https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north?tab=ball-by-ball'
OVER = 19

def get_rows(page):
    # Each row is read strictly from its own li; never from ul or article.
    return page.evaluate('''(over) => {
      const re = new RegExp('^' + over + '[.][0-9]{1,2}$');
      const result=[];
      for(const li of document.querySelectorAll('article ul > li')) {
        const labels=[...li.querySelectorAll('span')].map(s=>(s.textContent||'').trim()).filter(x=>re.test(x));
        if(!labels.length) continue;
        const lines=(li.innerText||'').split('\\n').map(s=>s.trim()).filter(Boolean);
        result.push({labels:[...new Set(labels)],lines,liTag:li.tagName.toLowerCase(),
          directChildren:[...li.children].map(c=>c.tagName.toLowerCase())});
      }
      return result;
    }''', OVER)

def classify(lines, label):
    # Keep names in memory only. Public report contains counts/status, not text.
    cleaned=[s for s in lines if s != label]
    pair=next((s for s in cleaned if re.search(r'\bto\b',s,re.I)),None)
    outcome=next((s for s in cleaned if re.search(r'dot ball|\b\d+\s+runs?\b|\bwide\b|\bno[ -]?ball\b|\bbowled\b|\bcaught\b|\blbw\b|\bstumped\b|\brun out\b',s,re.I)),None)
    if not outcome:
        return {'has_pair':bool(pair),'outcome':'UNKNOWN','runs':None,'valid':False}
    low=outcome.lower()
    if 'dot ball' in low:
        kind='DOT'; runs=0
    elif re.search(r'\bwide\b',low):
        kind='WIDE'; runs=None
    elif re.search(r'\bno[ -]?ball\b',low):
        kind='NO_BALL'; runs=None
    elif re.search(r'\b(bowled|caught|lbw|stumped|run out)\b',low):
        kind='WICKET'; runs=None
    else:
        m=re.search(r'\b(\d+)\s+runs?\b',low)
        kind='RUNS' if m else 'UNKNOWN'; runs=int(m.group(1)) if m else None
    return {'has_pair':bool(pair),'outcome':kind,'runs':runs,'valid':bool(pair) and kind!='UNKNOWN'}

def summarise(rows):
    by_label={}
    for row in rows:
        for label in row['labels']:
            by_label.setdefault(label,[]).append(classify(row['lines'],label))
    expected=[f'{OVER}.{i}' for i in range(1,7)]
    results={}
    for label in expected:
        matches=by_label.get(label,[])
        if len(matches)==1:
            results[label]=matches[0]
        else:
            results[label]={'has_pair':False,'outcome':'AMBIGUOUS' if matches else 'MISSING','runs':None,'valid':False}
    extra=[k for k in by_label if k not in expected]
    return {'over_reference':OVER,'rows_found':len(rows),'unique_labels_found':len(by_label),
            'duplicate_label_count':sum(len(v)-1 for v in by_label.values()),
            'unexpected_labels':extra,
            'per_ball':results,
            'recognized':sum(x['valid'] for x in results.values()),
            'passed_structural':all(x['valid'] for x in results.values()) and not extra,
            'numerical_reconciliation':'NOT_TESTED',
            'note':'Only row-local result recognition; extras and wickets are not yet numerically reconciled.'}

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
        report={'http_status':response.status if response else None,'test':summarise(rows),
                'privacy':'No player names or raw event descriptions in report.'}
        (out/'v34_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
        print(json.dumps(report,indent=2))
    except Exception as exc:
        (out/'v34_report.json').write_text(json.dumps({'error':type(exc).__name__,'detail':str(exc)[:160]}),encoding='utf-8')
        raise

if __name__=='__main__':main()
