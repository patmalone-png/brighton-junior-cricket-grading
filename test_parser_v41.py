"""Regression cases based on user-provided screenshots; anonymised names."""
from parser_v41 import parse_row,summarise

def row(label,desc):
    return {'label':label,'text':f'{label}\nB Bowler to A Batter : {desc}'}

def test():
    cases=[('No Run','DOT',0,True),('1 run','BAT',1,True),('4 runs','BAT',4,True),
           ('1wd','WIDE',1,False),('2wd','WIDE',2,False),('1nb','NO_BALL',1,False),
           ('1 run, 1nb','NO_BALL_COMBINED',2,False),('1b','BYE',1,True),
           ('1lb','LEG_BYE',1,True),('2lb','LEG_BYE',2,True)]
    for i,(desc,kind,runs,legal) in enumerate(cases):
        parsed,error=parse_row(row(f'1.{i+1}',desc))
        assert not error,(desc,error)
        assert (parsed['kind'],parsed['team_runs'],parsed['legal'])==(kind,runs,legal),desc
    for dismissal,bowler_wicket in [('Caught',True),('Run Out',False),('Bowled',True),('LBW',True),('Stumped',True)]:
        r={'label':'6.2','text':f'Out! {dismissal}. B Bowler to A Batter : A Batter dismissed'}
        parsed,error=parse_row(r)
        assert not error,(dismissal,error)
        assert parsed['bowler_wicket']==bowler_wicket
    ambiguous=row('9.1','1nb + 2 byes')
    parsed,error=parse_row(ambiguous)
    assert parsed is None and error
    print('V4.1 16 synthetic parsing checks passed')

if __name__=='__main__':test()
