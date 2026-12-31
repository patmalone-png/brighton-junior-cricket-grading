from pipeline_v44 import stage_a,stage_b,stage_c

def test():
    rows=[{'label':'9.1','text':'Out! Run Out. F Skurrie to F Wilson : 1 run, I Azar dismissed'},
          {'label':'1.6','text':'Out! Run Out. J Taylor to L Liyanage : L Liyanage dismissed\nR 4 B 5'},
          {'label':'6.2','text':'Out! Caught. W Riewoldt to H Parkin : H Parkin dismissed\nR 2 B 11'}]
    a,ids=stage_a(rows)
    assert a['player_pair_rows']==3
    assert ids[0]['striker']!=ids[0]['dismissed'] and ids[0]['batter_runs']==1
    assert ids[1]['batter_runs'] is None
    assert ids[2]['dismissal']=='CAUGHT'
    b=stage_b([{'rows':[['Name','R','B'],['A','4','5']]}]);assert b['table_count']==1
    c=stage_c(rows,ids,[])
    assert c['known_batter_runs']==1 and c['batting_events_with_unknown_runs']==1
    assert c['scorecard_reconciled'] is False
    print('V4.4 staged synthetic tests passed')
if __name__=='__main__':test()
