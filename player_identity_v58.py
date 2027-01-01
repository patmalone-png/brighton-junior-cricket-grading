"""Identity inventory for player rows only; private rows are non-blocking."""
import hashlib,re
UUID=re.compile(r'(?i)[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}')
def assess(rows,match_id,occurrence):
    items=[]; skipped=0
    for idx,row in enumerate(rows):
        cells=row.get('cells') or []
        label=(cells[0] if cells else '').strip().lower()
        if not cells or label in ('total','extras','fall of wickets','did not bat') or label.startswith(('total ','extras ','fall of wickets')):
            skipped+=1;continue
        # Skip unlinked non-performance summary rows; retain unlinked batting entries.
        if not row.get('links') and (len(cells)<4 or label in ('', 'bowling', 'batting')):
            skipped+=1;continue
        tokens={m.group(0).lower() for link in row.get('links',[]) for m in UUID.finditer(link)}
        kind='verified_link' if len(tokens)==1 else ('conflict' if len(tokens)>1 else 'provisional_private_or_unlinked')
        token=next(iter(tokens)) if len(tokens)==1 else f'{occurrence}:{row.get("table",0)}:{idx}'
        ref=hashlib.sha256(f'{match_id}:{token}'.encode()).hexdigest()[:20]
        items.append({'kind':kind,'reference':ref,'season_aggregation_eligible':len(tokens)==1})
    return {'player_rows':len(items),'summary_rows_excluded':skipped,'linked':sum(x['kind']=='verified_link' for x in items),'provisional':sum(x['kind']=='provisional_private_or_unlinked' for x in items),'conflicts':sum(x['kind']=='conflict' for x in items),'references':items,'privacy_nonblocking':True}
