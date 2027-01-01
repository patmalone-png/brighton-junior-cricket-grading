"""Evidence-only DOM mapping; no inferred player identity or innings selection."""
import re
from urllib.parse import urlparse

def inspect(elements, expected_runs=96, expected_wickets=3):
    score=[]; selectors=[]; links=[]
    for el in elements:
        text=el.get('text','')
        if re.search(r'(?<!\d)'+str(expected_wickets)+r'\s*/\s*'+str(expected_runs)+r'(?!\d)',text):
            score.append(el.get('tag','unknown'))
        if el.get('role') in ('tab','option','button') and re.search('innings|1st|2nd|3rd|4th',text,re.I):
            selectors.append(el.get('tag','unknown'))
        for href in el.get('links',[]):
            if '/player/' in urlparse(href).path: links.append(href)
    return {'score_candidate_elements':len(score),'innings_control_candidates':len(selectors),
            'player_links_observed':len(links),'published_wickets_verified':False,
            'player_identity_verified':False,'innings_identity_verified':False,
            'reason':'Candidates require association with the selected statistical innings and its teams.'}
