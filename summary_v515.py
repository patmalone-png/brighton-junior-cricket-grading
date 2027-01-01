"""Conservative scorecard summary-row evidence; no invented source totals."""
import re

def inspect(rows):
    candidates=[]
    for row in rows:
        cells=row.get('cells',[])
        text=' '.join(cells).strip()
        if row.get('links'):continue
        labels=[w for w in ('total','extras','wickets','byes','leg byes','wide','no ball') if re.search(r'\b'+re.escape(w)+r'\b',text,re.I)]
        candidates.append({'table':row.get('table'),'cell_count':len(cells),'labels':labels,'numeric_values':[int(x) for c in cells for x in re.findall(r'(?<!\d)\d+(?!\d)',c)][:12]})
    return {'unlinked_summary_candidates':candidates,'published_totals_verified':False,'published_extras_verified':False,'published_wickets_verified':False}
