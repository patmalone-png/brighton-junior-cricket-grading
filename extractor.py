"""Public PlayHQ match page diagnostic extractor. No login, private APIs or bypasses."""
import re
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

DEFAULT_URL = 'https://www.playhq.com/cricket-australia/org/south-east-cricket-association/seca-juniors-summer-202627/u12-b-north/game-centre/e5ef049a'

def validate_url(url):
    p = urlparse(url.strip())
    if p.scheme != 'https' or p.hostname != 'www.playhq.com' or '/game-centre/' not in p.path:
        raise ValueError('Enter a public https://www.playhq.com/.../game-centre/... URL')
    return url.strip()

def capture(url=DEFAULT_URL):
    url = validate_url(url)
    pages = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={'width': 1440, 'height': 1000})
        page = context.new_page()
        try:
            response = page.goto(url, wait_until='domcontentloaded', timeout=45000)
            page.wait_for_timeout(3500)
            for tab in ('Scorecard', 'Line-up'):
                loc = page.get_by_role('tab', name=re.compile(re.escape(tab), re.I))
                if not loc.count():
                    loc = page.get_by_text(tab, exact=True)
                if loc.count():
                    try:
                        loc.first.click(timeout=3000)
                        page.wait_for_timeout(1000)
                    except Exception:
                        pass
                pages.append({'tab': tab, 'html': page.content(), 'text': page.locator('body').inner_text(timeout=10000)})
            title = page.title()
            status = response.status if response else None
            final_url = page.url
        finally:
            browser.close()
    return {'url': url, 'final_url': final_url, 'title': title, 'http_status': status, 'pages': pages}

def parse(captured):
    rows = []
    for snapshot in captured['pages']:
        soup = BeautifulSoup(snapshot['html'], 'html.parser')
        # Preserve raw table data. PlayHQ may use divs instead, in which case
        # the text snapshot is retained for inspecting and refining selectors.
        for index, table in enumerate(soup.select('table')):
            for tr in table.select('tr'):
                cells = [x.get_text(' ', strip=True) for x in tr.select('th,td')]
                if cells:
                    rows.append({'view': snapshot['tab'], 'table': index + 1, 'cells': cells})
    return rows
