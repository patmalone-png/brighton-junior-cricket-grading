"""Small, read-only Play Cricket navigation feasibility probe.

Only public pages; no authentication or bypasses. GitHub output contains no player names.
"""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urljoin, urlparse
from playwright.sync_api import sync_playwright

CLUB = 'https://play.cricket.com.au/club/brighton-cricket-club/e417d021-87d8-eb11-a7ad-2818780da0cc?tab=teams'
MATCH = 'https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north?tab=scorecard'
HOST = 'play.cricket.com.au'

def allowed(url):
    p = urlparse(url)
    return p.scheme == 'https' and p.hostname == HOST and p.path.startswith(('/club/', '/team/', '/match/', '/competition/'))

def links(page):
    entries = page.locator('a[href]').evaluate_all('els => els.map(e => ({href:e.href, text:(e.innerText || e.getAttribute("aria-label") || "").trim()}))')
    found = {}
    for e in entries:
        u = e['href'].split('#')[0]
        if allowed(u):
            found[u] = e['text'][:90]
    return [{'url': u, 'label': label} for u, label in found.items()]

def visit(page, url, tab=None):
    result = {'url': url, 'http_status': None, 'loaded': False, 'links': [], 'text_length': 0, 'keywords': {}, 'error': None}
    try:
        response = page.goto(url, wait_until='domcontentloaded', timeout=35000)
        page.wait_for_timeout(2200)
        if tab:
            # SPA tabs sometimes require a click even when query param is present.
            target = page.get_by_role('tab', name=re.compile(tab, re.I))
            if not target.count():
                target = page.get_by_text(re.compile('^' + re.escape(tab) + '$', re.I))
            if target.count():
                try:
                    target.first.click(timeout=2500)
                    page.wait_for_timeout(1200)
                except Exception:
                    pass
        text = page.locator('body').inner_text(timeout=12000)
        result.update(http_status=response.status if response else None, loaded=True,
                      final_url=page.url, links=links(page), text_length=len(text))
        low = text.lower()
        result['keywords'] = {k: k in low for k in ['teams', 'fixtures', 'scorecard', 'ball by ball', 'batting', 'bowling', 'wides', 'no balls', 'over 1']}
        # Deliberately do not store raw player names or page text in public Actions artifacts.
    except Exception as exc:
        result['error'] = f'{type(exc).__name__}: {str(exc)[:250]}'
    return result

def run(club_url=CLUB, match_url=MATCH):
    if not allowed(club_url) or not allowed(match_url):
        raise ValueError('Only public play.cricket.com.au club/team/match links are permitted')
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={'width': 1400, 'height': 900})
        page = context.new_page()
        try:
            club = visit(page, club_url, 'Teams')
            # Bounded discovery: collect only links exposed by rendered public page.
            candidates = [x['url'] for x in club['links'] if '/team/' in x['url']]
            candidates = list(dict.fromkeys(candidates))[:3]
            teams = [visit(page, url) for url in candidates]
            discovered = []
            for team in teams:
                discovered.extend(x['url'] for x in team['links'] if '/match/' in x['url'])
            discovered = list(dict.fromkeys(discovered))[:2]
            discovered_matches = [visit(page, url, 'Scorecard') for url in discovered]
            scorecard = visit(page, match_url, 'Scorecard')
            ball_url = match_url.split('?')[0] + '?tab=ball-by-ball'
            ball_by_ball = visit(page, ball_url, 'Ball by ball')
            return {'club': club, 'team_pages': teams, 'discovered_match_pages': discovered_matches,
                    'known_match_scorecard': scorecard, 'known_match_ball_by_ball': ball_by_ball,
                    'notes': ['Navigation is bounded to three team pages and two discovered matches.',
                              'Links listed in this diagnostic may contain team names but not individual player names.',
                              'A keyword match does not prove complete ball-by-ball extraction.',
                              'Missing links may be caused by JavaScript navigation without anchor tags.']}
        finally:
            browser.close()

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--club', default=CLUB)
    parser.add_argument('--match', default=MATCH)
    args = parser.parse_args()
    out = Path('output')
    out.mkdir(exist_ok=True)
    try:
        data = run(args.club, args.match)
        (out / 'navigation_report.json').write_text(json.dumps(data, indent=2), encoding='utf-8')
        summary = {
            'club_loaded': data['club']['loaded'],
            'club_http_status': data['club']['http_status'],
            'club_team_links': sum('/team/' in x['url'] for x in data['club']['links']),
            'team_pages_tested': len(data['team_pages']),
            'match_pages_discovered': len(data['discovered_match_pages']),
            'known_scorecard_loaded': data['known_match_scorecard']['loaded'],
            'known_scorecard_keywords': data['known_match_scorecard']['keywords'],
            'known_ball_by_ball_loaded': data['known_match_ball_by_ball']['loaded'],
            'known_ball_by_ball_keywords': data['known_match_ball_by_ball']['keywords'],
        }
        (out / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
        print(json.dumps(summary, indent=2))
    except Exception as exc:
        (out / 'error.txt').write_text(f'{type(exc).__name__}: {exc}', encoding='utf-8')
        raise
