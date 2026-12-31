"""Privacy-safe duck-cell diagnostic and conservative score parsing."""
import json,re
from pathlib import Path
from playwright.sync_api import sync_playwright
URL='https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north?tab=scorecard'
def parse_score(text,has_duck_icon=False):
    t=text.strip().replace('*','')
    if t.isdecimal():return int(t)
    if '🦆' in t or t.casefold()=='duck' or (has_duck_icon and not t):return 0
    return None
def run():
    out=Path('output');out.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True);page=browser.new_page()
        try:
            r=page.goto(URL,wait_until='domcontentloaded',timeout=45000);page.wait_for_timeout(3000)
            status=r.status if r else None
            cells=page.evaluate('''() => [...document.querySelectorAll('table')].slice(0,1).flatMap(t=>[...t.querySelectorAll('tr')].slice(1).map(tr=>{
              const c=[...tr.querySelectorAll('th,td')];const cell=c[2];if(!cell)return null;
              const text=(cell.innerText||'').trim();
              return {text,hasSvg:!!cell.querySelector('svg'),hasImg:!!cell.querySelector('img'),
                svgTitle:!!cell.querySelector('svg title'),imgAlt:!!cell.querySelector('img[alt]'),
                ariaLabel:!!cell.querySelector('[aria-label]'),htmlLength:cell.innerHTML.length};
            }).filter(Boolean))''') if status==200 else []
        finally:browser.close()
    # No names or SVG/image content exported. Blank cells with SVG are candidates only.
    report={'http_status':status,'status':'ACCESS_FAILED' if status!=200 else 'DUCK_CELL_INSPECTION',
            'runs_cells':[{'row_index':i+1,'numeric':parse_score(c['text']),
              'blank_with_svg_candidate':not c['text'] and c['hasSvg'],
              'blank_with_image_candidate':not c['text'] and c['hasImg'],
              'has_svg_title':c['svgTitle'],'has_image_alt':c['imgAlt'],
              'has_aria_label':c['ariaLabel'],'html_length':c['htmlLength']} for i,c in enumerate(cells)],
            'note':'An icon candidate is not automatically zero until the specific duck representation is verified.'}
    (out/'v49_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({'status':report['status'],'cells':len(report['runs_cells'])}))
if __name__=='__main__':run()
