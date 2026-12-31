"""Play Cricket V3.1: bounded, read-only, privacy-safe match reconciliation probe."""
import json
import re
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from parse_v31 import parse_events, parse_scorecard_tables, reconcile

MATCH = 'https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north'

def capture(page, tab):
    response = page.goto(MATCH + '?tab=' + tab, wait_until='domcontentloaded', timeout=40000)
    page.wait_for_timeout(3200)
    title = 'Ball by ball' if tab == 'ball-by-ball' else 'Scorecard'
    for locator in (page.get_by_role('tab', name=re.compile(title, re.I)), page.get_by_text(title, exact=True)):
        if locator.count():
            try:
                locator.first.click(timeout=2000)
                page.wait_for_timeout(1100)
                break
            except Exception:
                pass
    return {'status': response.status if response else None,
            'text': page.locator('body').inner_text(timeout=12000), 'html': page.content()}

def main():
    out = Path('output')
    out.mkdir(exist_ok=True)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={'width': 1440, 'height': 900})
            try:
                score = capture(page, 'scorecard')
                ball = capture(page, 'ball-by-ball')
            finally:
                browser.close()
        events, event_diagnostics = parse_events(ball['text'])
        tables = parse_scorecard_tables(score['html'])
        validation = reconcile(events, tables)
        report = {'match_id': urlparse(MATCH).path.split('/')[2],
                  'http': {'scorecard': score['status'], 'ball_by_ball': ball['status']},
                  'source_characters': {'scorecard': len(score['text']), 'ball_by_ball': len(ball['text'])},
                  'scorecard': {'table_count': len(tables), 'table_rows': sum(len(t['rows']) for t in tables),
                                'column_header_signatures': [t['headers'] for t in tables]},
                  'deliveries': event_diagnostics, 'validation': validation,
                  'note': 'This report excludes player names and raw delivery descriptions for public GitHub safety.'}
        (out / 'v31_report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
        print(json.dumps(report, indent=2))
    except Exception as exc:
        (out / 'v31_report.json').write_text(json.dumps({'error': type(exc).__name__, 'message': str(exc)[:180]}), encoding='utf-8')
        raise

if __name__ == '__main__':
    main()
