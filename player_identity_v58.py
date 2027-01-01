"""Privacy-preserving scorecard identity inventory; no invented cross-match IDs."""
import hashlib,re
from urllib.parse import urlparse
UUID=re.compile(r'(?i)[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}')
def assess(rows, match_id, occurrence):
    items=[]
    for idx,row in enumerate(rows):
        links=row.get('links') or []
        tokens={m.group(0).lower() for link in links for m in UUID.finditer(link)}
        if len(tokens)==1:
            kind='uuid_linked'; token=next(iter(tokens)); stable=True
        elif len(tokens)>1:
            kind='conflicting_links';token=f'{occurrence}:{idx}';stable=False
        else:
            kind='private_or_unlinked';token=f'{occurrence}:{idx}';stable=False
        ref=hashlib.sha256(f'{match_id}:{token}'.encode()).hexdigest()[:20]
        items.append({'row':idx,'kind':kind,'reference':ref,'season_aggregation_eligible':stable})
    return {'rows':len(items),'uuid_linked':sum(x['kind']=='uuid_linked' for x in items),'private_or_unlinked':sum(x['kind']=='private_or_unlinked' for x in items),'conflicting_links':sum(x['kind']=='conflicting_links' for x in items),'references':items,'privacy_nonblocking':True,'identity_conflict_requires_review':any(x['kind']=='conflicting_links' for x in items)}
