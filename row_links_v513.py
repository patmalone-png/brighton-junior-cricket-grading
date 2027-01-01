"""Aggregate scorecard row-link associations without exposing junior identities."""
from urllib.parse import urlparse
from collections import Counter

def summarise(rows):
    counts=Counter(); linked=0; ambiguous=0; tokens=[]
    for row in rows:
        links=[urlparse(x).path.rstrip('/').split('/')[-1] for x in row.get('links',[]) if '/player/' in urlparse(x).path]
        unique=set(links)
        if unique:linked+=1;tokens.extend(unique)
        if len(unique)>1:ambiguous+=1
        counts[str(len(unique))]+=1
    return {'scorecard_rows':len(rows),'rows_with_player_links':linked,'rows_without_player_links':len(rows)-linked,'rows_with_multiple_distinct_links':ambiguous,'distinct_tokens_across_rows':len(set(tokens)),'link_counts_per_row':dict(counts),'stable_player_ids_verified':False}
