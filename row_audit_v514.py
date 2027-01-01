"""Classify scorecard rows and verify link consistency without exporting identities."""
from collections import defaultdict
from urllib.parse import urlparse
import re

def audit(rows):
    by_token=defaultdict(set); categories={}; unlinked=[]; ambiguous=[]
    for row in rows:
        table=row['table'];cells=row.get('cells',[]);links=row.get('links',[])
        tokens={urlparse(h).path.rstrip('/').split('/')[-1] for h in links if '/player/' in urlparse(h).path}
        kind='batting' if table==0 else 'bowling' if table==1 else 'other'
        categories[kind]=categories.get(kind,0)+1
        if not tokens:unlinked.append({'table':table,'category':kind,'numeric_cells':sum(bool(re.fullmatch(r'\d+(?:\.\d+)?',c.strip())) for c in cells)})
        if len(tokens)>1:ambiguous.append({'table':table,'category':kind})
        for token in tokens:by_token[token].add(kind)
    return {'row_categories':categories,'unlinked_row_shapes':unlinked,'ambiguous_row_shapes':ambiguous,
            'tokens_in_both_batting_and_bowling':sum({'batting','bowling'}<=v for v in by_token.values()),
            'unique_tokens':len(by_token),'stable_ids_verified':False}
