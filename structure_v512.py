"""Privacy-preserving DOM structure evidence, not player identity verification."""
import re
from collections import Counter
from urllib.parse import urlparse

def inspect_links(hrefs):
    paths=[urlparse(h).path for h in hrefs if '/player/' in urlparse(h).path]
    ids=[p.rstrip('/').split('/')[-1] for p in paths]
    return {'candidate_links':len(ids),'unique_candidate_tokens':len(set(ids)),
            'duplicate_link_count':len(ids)-len(set(ids)),
            'token_format_counts':dict(Counter('uuid' if re.fullmatch(r'[0-9a-f-]{36}',i,re.I) else 'other' for i in ids)),
            'stable_ids_verified':False}

def inspect_scripts(scripts):
    return {'script_count':len(scripts),'json_parseable_count':sum(isinstance(s,dict) for s in scripts),
            'top_level_keys':sorted({str(k) for s in scripts if isinstance(s,dict) for k in s})[:50],
            'innings_relationship_verified':False}
