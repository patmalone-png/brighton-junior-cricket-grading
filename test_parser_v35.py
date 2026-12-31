"""Synthetic event fixture from visible Over 20 screenshot; no player names."""
from parser_v35 import build

def test_example():
    chronological=[('19.1','No Run'),('19.2','No Run'),('19.3','1 run'),('19.4','No Run'),
                   ('19.5','1nb'),('19.5','No Run'),('19.6','1wd'),('19.6','1 run')]
    rows=[{'label':label,'text':label+' Bowler to Batter : '+desc} for label,desc in reversed(chronological)]
    r=build(rows)
    assert r['pass_expected_over'],r
    assert r['actual_deliveries']==8 and r['legal_deliveries']==6 and r['total_runs']==4

if __name__=='__main__':
    test_example()
    print('Synthetic fixture passed')
