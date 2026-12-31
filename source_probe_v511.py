"""Read-only source structure diagnostic. Never treats unverified IDs as verified."""
import re
from urllib.parse import urlparse

def inspect_source(html, text):
    labels=['total','extras','byes','leg byes','wides','no balls','wickets','innings']
    return {'label_occurrences':{x:len(re.findall(re.escape(x),text,re.I)) for x in labels},
            'has_structured_data':bool(re.search(r'application/ld\+json|__NEXT_DATA__',html,re.I)),
            'candidate_player_link_count':len(re.findall(r'href=["\'][^"\']*/player/',html,re.I)),
            'published_total_verified':False,'innings_id_verified':False,'player_ids_verified':False}
