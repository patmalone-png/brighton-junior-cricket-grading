from parser_v43 import parse,summarise

def test():
    samples=[
      ('9.1','Out! Run Out. F Skurrie to F Wilson : 1 run, I Azar dismissed\nIsaac Azar\nR 0 B 9 SR 0.00','RUN_OUT',1,False,False),
      ('1.6','Out! Run Out. J Taylor to L Liyanage : L Liyanage dismissed\nLaken Liyanage\nR 4 B 5 SR 80.00','RUN_OUT',None,False,True),
      ('6.2','Out! Caught. W Riewoldt to H Parkin : H Parkin dismissed\nR 2 B 11 SR 18.18','CAUGHT',0,True,True),
    ]
    for label,text,kind,runs,credit,same in samples:
        item,error=parse({'label':label,'text':text})
        assert not error,(label,error)
        assert (item['dismissal'],item['team_runs'],item['bowler_wicket'],item['dismissed_is_striker'])==(kind,runs,credit,same),(label,item)
    for desc,runs in [('1 run, 1nb',2),('1lb',1),('2wd',2),('No Run',0)]:
        item,error=parse({'label':'1.3','text':f'B Bowler to A Batter : {desc}'})
        assert not error and item['team_runs']==runs,(desc,error)
    print('V4.3 seven synthetic regression cases passed')
if __name__=='__main__':test()
