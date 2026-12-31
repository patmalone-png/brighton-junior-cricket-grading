"""Wicket regression tests with simulated cumulative batter summary text."""
from parser_v42 import parse_row,summarise

def test():
    examples=[
      ('1.6','Out! Run Out. J Taylor to L Liyanage : L Liyanage dismissed\nLaken Liyanage\nR 4 B 5 4s 0 6s 0 SR 80.00','RUN_OUT',False,False),
      ('6.2','Out! Caught. W Riewoldt to H Parkin : H Parkin dismissed\nHarrison Parkin\nR 2 B 11 4s 0 6s 0 SR 18.18','CAUGHT',True,True),
      ('9.1','Out! Bowled. B Bowler to A Batter : A Batter dismissed\nR 1 B 7 SR 14.28','BOWLED',True,True),
    ]
    for label,text,kind,credit,runs_known in examples:
        item,error=parse_row({'label':label,'text':text})
        assert not error,(label,error)
        assert item['dismissal']==kind and item['bowler_wicket']==credit
        assert (item['team_runs'] is not None)==runs_known
    # Preserve previous complex-scoring support.
    item,error=parse_row({'label':'1.3','text':'B Bowler to A Batter : 1 run, 1nb'})
    assert not error and item['team_runs']==2 and not item['legal']
    print('V4.2 four synthetic regression cases passed')

if __name__=='__main__':test()
