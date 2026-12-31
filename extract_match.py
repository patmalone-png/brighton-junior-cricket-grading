"""Read-only public Play Cricket capture. Never bypass authentication."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from parse_scorecard import parse_scorecard
from parse_deliveries import parse_deliveries
from validate_match import validate

MATCH = 'https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north'

def valid(url):
    p = urlparse(url)
    if p.scheme != 'https' or p.hostname != 'play.cricket.com.au' or not p.path.startswith('/match/'):
        raise ValueError('Only public Play Cricket match URLs are accepted')
    return url.split('?')[0]

def read_tab(page, url, name):
    response = page.goto(url + '?tab=' + ('ball-by-ball' if name == 'ball_by_ball' else 'scorecard'), wait_until='domcontentloaded', timeout=40000)
    page.wait_for_timeout(2500)
    label = 'Ball by ball' if name == 'ball_by_ball' else 'Scorecard'
    for selector in [page.get_by_role('tab', name=re.compile(label, re.I)), page.get_by_text(label, exact=True)]:
        if selector.count():
            try:
                selector.first.click(timeout=1800)
                page.wait_for_timeout(900)
                break
            except Exception:
                pass
    return {'status': response.status if response else None, 'url': page.url,
            'text': page.locator('body').inner_text(timeout=12000),
            'html': page.content()}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--url', default=MATCH)
    parser.add_argument('--local-sensitive-output', action='store_true', help='Only for authorised local use; never use on public GitHub')
    args = parser.parse_args()
    url = valid(args.url)
    out = Path('output')
    out.mkdir(exist_ok=True)
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={'width': 1440, 'height': 1000})
            try:
                score = read_tab(page, url, 'scorecard')
                balls = read_tab(page, url, 'ball_by_ball')
            finally:
                browser.close()
        score_data = parse_scorecard(score['text'], score['html'])
        ball_data = parse_deliveries(balls['text'])
        checks = validate(score_data, ball_data)
        summary = {'match_id': urlparse(url).path.split('/')[2],
                   'scorecard_http': score['status'], 'ball_by_ball_http': balls['status'],
                   'scorecard_text_chars': len(score['text']), 'ball_by_ball_text_chars': len(balls['text']),
                   'scorecard_table_rows': score_data['table_row_count'],
                   'scorecard_candidate_players': len(score_data['players']),
                   'delivery_events_parsed': len(ball_data['events']),
                   'over_headings_detected': ball_data['over_headings'],
                   'validation': checks,
                   'warning': 'A 200 response or nonzero event count does not prove full match extraction.'}
        (out / 'v3_public_diagnostic.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
        print(json.dumps(summary, indent=2))
        if args.local_sensitive_output:
            sensitive = {'scorecard': score_data, 'ball_by_ball': ball_data,
                         'scorecard_text': score['text'], 'ball_by_ball_text': balls['text']}
            (out / 'LOCAL_PRIVATE_match_data.json').write_text(json.dumps(sensitive, indent=2, ensure_ascii=False), encoding='utf-8')
    except Exception as exc:
        (out / 'v3_public_diagnostic.json').write_text(json.dumps({'error_type': type(exc).__name__, 'error': str(exc)[:250]}), encoding='utf-8')
        raise

if __name__ == '__main__':
    main()
