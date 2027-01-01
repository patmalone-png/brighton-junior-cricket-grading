import hashlib

def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()[:16]
def report(samples,original):
    return {'original_index':original,'options':[{'index':s['index'],'score':s.get('score'),'table_fingerprint':digest(s['table']),'changed_from_original':s['table']!=samples[original]['table']} for s in samples],'switching_tested':len(samples)>1,'restoration_requested':True,'status':'REVIEW_REQUIRED'}
