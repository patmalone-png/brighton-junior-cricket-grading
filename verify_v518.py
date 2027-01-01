import re
from urllib.parse import urlparse
UUID=re.compile(r'^[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}$',re.I)
def inspect(rows,heading,expected_total=96,expected_wickets=3):
    tokens=[]
    for row in rows:
        for link in row.get('links',[]):
            path=urlparse(link).path
            if '/player/' in path:
                token=path.split('/player/',1)[1].split('/',1)[0]
                if UUID.fullmatch(token):tokens.append(token.lower())
    scores=re.findall(r'(?<!\d)(\d{1,2})\s*/\s*(\d{1,3})(?!\d)',heading)
    matching=[(int(w),int(r)) for w,r in scores if int(w)==expected_wickets and int(r)==expected_total]
    return {'linked_player_rows':len(tokens),'unique_player_uuids':len(set(tokens)), 'published_wickets_match':len(matching)==1,'published_wickets_verified':len(matching)==1,'player_id_format_valid':len(tokens)>0,'player_identity_verified':False,'innings_identity_verified':False,'status':'REVIEW_REQUIRED'}
