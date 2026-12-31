"""Offline synthetic regression checks for the staged pipeline."""
from pipeline_v40 import extract_articles,report

def test():
    events=[('19.1','No Run'),('19.2','No Run'),('19.3','1 run'),('19.4','No Run'),
            ('19.5','1nb'),('19.5','No Run'),('19.6','1wd'),('19.6','1 run')]
    article={'article_index':0,'heading':'Over 20','rows':[
        {'index':i,'label':label,'text':f'{label}\nSynthetic Bowler to Synthetic Batter : {outcome}'}
        for i,(label,outcome) in enumerate(reversed(events))]}
    parsed,issues,info,total=extract_articles([article])
    assert total==8 and len(parsed)==8 and not issues,(total,issues)
    assert sum(x.total_runs for x,_,_ in parsed)==4
    assert sum(x.legal_delivery for x,_,_ in parsed)==6
    d=report('D',200,[article],parsed,issues,info,total,200,[])
    assert d['reconciliation']['passed'] is False
    assert d['innings']['status']=='UNVERIFIED'
    print('V4.0 synthetic stage regression passed')

if __name__=='__main__':test()
