"""V3.2: privacy-safe structural inspection of public Play Cricket delivery markup."""
import json
import re
from collections import Counter
from pathlib import Path
from playwright.sync_api import sync_playwright

URL = 'https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north?tab=ball-by-ball'
BALL = re.compile(r'^\d{1,3}\.\d{1,2}$')
OVER = re.compile(r'^Over\s+\d+$', re.I)
KEYWORDS = {'dot': r'\bdot ball\b', 'wide': r'\bwide(?:s)?\b', 'no_ball': r'\bno[ -]?ball\b',
            'wicket': r'\b(?:bowled|caught|run out|lbw|stumped)\b',
            'retired': r'\bretired\b', 'run': r'\b\d+\s+runs?\b'}

def structural_probe(page):
    # Browser-side DOM traversal returns structural metadata only, never names or text.
    return page.evaluate('''() => {
      const nodes = [...document.querySelectorAll('body *')].filter(e =>
        e.children.length === 0 && /^\\d{1,3}\\.\\d{1,2}$/.test((e.textContent||'').trim()));
      return nodes.slice(0, 12).map(e => {
        const parent = e.parentElement;
        const grand = parent && parent.parentElement;
        return {leafTag:e.tagName.toLowerCase(), parentTag:parent?.tagName.toLowerCase()||null,
          grandTag:grand?.tagName.toLowerCase()||null,
          siblingCount:parent?.children.length||0,
          grandChildCount:grand?.children.length||0,
          parentChildTags:parent?[...parent.children].slice(0,8).map(x=>x.tagName.toLowerCase()):[],
          grandChildTags:grand?[...grand.children].slice(0,8).map(x=>x.tagName.toLowerCase()):[]};
      });
    }''')

def analyse(text):
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    markers = [i for i, line in enumerate(lines) if BALL.fullmatch(line)]
    over_markers = [i for i, line in enumerate(lines) if OVER.fullmatch(line)]
    positions = Counter()
    window_keyword_counts = Counter()
    for i in markers:
        for offset in range(1, min(7, len(lines) - i)):
            s = lines[i + offset]
            if re.search(r'\bto\b', s, re.I):
                positions[f'pair_at_plus_{offset}'] += 1
            for name, pattern in KEYWORDS.items():
                if re.search(pattern, s, re.I):
                    window_keyword_counts[f'{name}_at_plus_{offset}'] += 1
    # No player names, no page excerpts, no raw HTML.
    return {'rendered_text_length': len(text), 'nonempty_lines': len(lines),
            'delivery_markers': len(markers), 'over_headings': len(over_markers),
            'relative_line_positions': dict(positions),
            'keyword_positions': dict(window_keyword_counts),
            'example_marker_line_indices': markers[:5]}

def main():
    out = Path('output')
    out.mkdir(exist_ok=True)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={'width': 1440, 'height': 900})
            try:
                response = page.goto(URL, wait_until='domcontentloaded', timeout=40000)
                page.wait_for_timeout(3500)
                tab = page.get_by_role('tab', name=re.compile('ball by ball', re.I))
                if tab.count():
                    try:
                        tab.first.click(timeout=1800)
                        page.wait_for_timeout(1000)
                    except Exception:
                        pass
                text = page.locator('body').inner_text(timeout=12000)
                report = {'http_status': response.status if response else None,
                          'text_structure': analyse(text), 'dom_structure': structural_probe(page),
                          'purpose': 'Determine how delivery number, player pair, icon and description are positioned.',
                          'next_step': 'Use the observed structure to revise parser; do not treat this as reconciliation.'}
            finally:
                browser.close()
        (out / 'v32_structure_report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
        print(json.dumps(report, indent=2))
    except Exception as exc:
        (out / 'v32_structure_report.json').write_text(json.dumps({'error': type(exc).__name__, 'detail': str(exc)[:160]}), encoding='utf-8')
        raise

if __name__ == '__main__':
    main()
