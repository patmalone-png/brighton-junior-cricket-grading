"""Synthetic regression fixture based on the user-supplied Over 20 screenshot."""
from integrate_v37 import process,parse_row

def test():
    chronological=[('19.1','No Run'),('19.2','No Run'),('19.3','1 run'),('19.4','No Run'),
                   ('19.5','1nb'),('19.5','No Run'),('19.6','1wd'),('19.6','1 run')]
    rows=[{'label':label,'text':f'{label}\nSynthetic Bowler to Synthetic Batter : {outcome}'}
          for label,outcome in reversed(chronological)]
    report=process(rows)
    assert report['one_over_acceptance_passed'],report
    assert report['accepted_events']==8 and report['legal_deliveries']==6 and report['total_runs']==4
    invalid={'label':'19.4','text':'19.4\nSynthetic Bowler to Synthetic Batter : 1nb + 2 byes'}
    obj,reason=parse_row(invalid,1)
    assert obj is None and reason=='unsupported_or_ambiguous_scoring_description'
    print('9 synthetic integration checks passed (8 events + 1 ambiguous case)')

if __name__=='__main__':test()
