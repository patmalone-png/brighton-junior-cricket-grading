"""V3.3 one-over DOM acceptance test. No private data or bypasses."""
import json
import re
from pathlib import Path
from playwright.sync_api import sync_playwright

URL = 'https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north?tab=ball-by-ball'
# A 20-over innings uses 19.x delivery references. Only one over is tested.
OVER = 19

def inspect(page, over):
    # Inspect leaf nodes for the selected over; walk ancestors to find a
    # smallest container holding player pair + scoring result.
    return page.evaluate('''(over) => {
      const rx = new RegExp('^' + over + '[.][0-9]{1,2}$');
      const leaves = [...document.querySelectorAll('body *')].filter(e =>
        e.children.length===0 && rx.test((e.textContent||'').trim()));
      return leaves.slice(0,30).map(leaf => {
        const ancestors=[];
        let n=leaf;
        for(let depth=0;depth<6 && n;depth++,n=n.parentElement){
          const text=(n.innerText||'').trim();
          ancestors.push({depth,tag:n.tagName.toLowerCase(),length:text.length,
            hasPair:/\\bto\\b/i.test(text),hasDot:/dot ball/i.test(text),
            hasRuns:/\\b\\d+ runs?\\b/i.test(text),
            hasExtra:/\\b(wide|no.ball|bye)\\b/i.test(text),
            hasWicket:/\\b(bowled|caught|lbw|stumped|run out)\\b/i.test(text),
            childTags:[...n.children].slice(0,8).map(c=>c.tagName.toLowerCase())});
        }
        const candidate=ancestors.find(a=>a.hasPair && (a.hasDot||a.hasRuns||a.hasExtra||a.hasWicket));
        return {ball:(leaf.textContent||'').trim(), candidateDepth:candidate?.depth??null,
          candidateTag:candidate?.tag??null, candidateHasResult:!!candidate,
          ancestors};
      });
    }''', over)

def evaluate(records):
    # Strict: one over only, six distinct legal delivery numbers, every
    # candidate container contains pair and a recognisable scoring outcome.
    by_ball={}
    for r in records:
        by_ball.setdefault(r['ball'], []).append(r)
    expected={f'{OVER}.{i}' for i in range(1,7)}
    found=set(by_ball)
    matched={b for b in expected if any(x['candidateHasResult'] for x in by_ball.get(b,[]))}
    return {'over_reference': OVER, 'expected_ball_labels': sorted(expected),
            'observed_ball_labels': sorted(found),
            'recognized_ball_labels': sorted(matched),
            'marker_nodes_found': len(records),
            'all_six_present': expected.issubset(found),
            'all_six_have_pair_and_result': matched==expected,
            'passed': expected.issubset(found) and matched==expected,
            'limitation': 'Container recognition is structural only; exact run attribution and extras arithmetic remain unverified.'}

def main():
    out=Path('output'); out.mkdir(exist_ok=True)
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True)
            page=browser.new_page(viewport={'width':1440,'height':900})
            try:
                response=page.goto(URL,wait_until='domcontentloaded',timeout=40000)
                page.wait_for_timeout(3500)
                records=inspect(page,OVER)
            finally:
                browser.close()
        result={'http_status':response.status if response else None,
                'acceptance':evaluate(records),
                'dom_candidates':records[:10],
                'privacy':'No player names or raw delivery text stored.'}
        (out/'v33_acceptance.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        print(json.dumps({'http_status':result['http_status'],'acceptance':result['acceptance']},indent=2))
    except Exception as exc:
        (out/'v33_acceptance.json').write_text(json.dumps({'error':type(exc).__name__,'detail':str(exc)[:160]}),encoding='utf-8')
        raise

if __name__=='__main__':
    main()
