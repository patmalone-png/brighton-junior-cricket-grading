import hashlib

def summarise(samples):
    out=[{'index':s['index'],'delivery_count':s['count'],'fingerprint':hashlib.sha256(s['text'].encode()).hexdigest()[:16],'nonempty':bool(s['text'].strip()) and s['count']>0} for s in samples]
    distinct=len({x['fingerprint'] for x in out})==len(out) and len(out)>0
    return {'occurrences':out,'distinct_content':distinct,'all_have_deliveries':all(x['nonempty'] for x in out) and bool(out),'numerically_reconciled':False,'status':'REVIEW_REQUIRED'}
