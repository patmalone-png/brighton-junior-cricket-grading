"""Synthetic scoring cases; no junior player identities or live network access."""
import json
from pathlib import Path
from delivery_model import Delivery,Call,Contact,Dismissal

def event(n,call=Call.LEGAL,contact=Contact.NONE,**kw):
    return Delivery(match_id='synthetic',innings_id='1',event_sequence=n,
                    ball_label=f'19.{n}',call=call,contact=contact,**kw)

def run():
    valid=[
      ('dot',event(1),0,True,0,False),
      ('bat_two',event(2,contact=Contact.BAT,batter_runs=2),2,True,2,False),
      ('wide_three',event(3,call=Call.WIDE,wide_extras=3),3,False,3,False),
      ('wide_runout',event(4,call=Call.WIDE,wide_extras=2,dismissal=Dismissal.RUN_OUT,dismissed_player_id='synthetic-player'),2,False,2,False),
      ('no_ball_four',event(5,call=Call.NO_BALL,contact=Contact.BAT,batter_runs=4,no_ball_extras=1),5,False,5,False),
      ('no_ball_byes',event(6,call=Call.NO_BALL,byes=2,no_ball_extras=1),3,False,1,False),
      ('no_ball_legbyes',event(7,call=Call.NO_BALL,contact=Contact.BODY,leg_byes=1,no_ball_extras=1),2,False,1,False),
      ('no_ball_runout',event(8,call=Call.NO_BALL,no_ball_extras=1,dismissal=Dismissal.RUN_OUT,dismissed_player_id='synthetic-player'),1,False,1,False),
      ('bowled',event(9,dismissal=Dismissal.BOWLED,dismissed_player_id='synthetic-player'),0,True,0,True),
      ('ordinary_bye',event(10,byes=2),2,True,0,False),
      ('wide_stumped',event(11,call=Call.WIDE,wide_extras=1,dismissal=Dismissal.STUMPED,dismissed_player_id='synthetic-player'),1,False,1,True),
    ]
    invalid=[
      ('caught_no_ball',event(12,call=Call.NO_BALL,no_ball_extras=1,dismissal=Dismissal.CAUGHT,dismissed_player_id='synthetic-player')),
      ('bat_runs_wide',event(13,call=Call.WIDE,contact=Contact.BAT,wide_extras=1,batter_runs=2)),
      ('no_ball_and_wide',event(14,call=Call.NO_BALL,no_ball_extras=1,wide_extras=1)),
      ('no_ball_extra_misallocated',event(15,call=Call.NO_BALL,no_ball_extras=3)),
      ('bowled_wide',event(16,call=Call.WIDE,wide_extras=1,dismissal=Dismissal.BOWLED,dismissed_player_id='synthetic-player')),
    ]
    results=[]
    for name,obj,total,legal,bowler_runs,bowler_wicket in valid:
        assert not obj.validate(),(name,obj.validate())
        assert (obj.total_runs,obj.legal_delivery,obj.bowler_runs_conceded,obj.bowler_wicket)==(total,legal,bowler_runs,bowler_wicket),name
        results.append({'case':name,'expected_valid':True,'passed':True,**obj.public_record()})
    for name,obj in invalid:
        assert obj.validate(),name
        results.append({'case':name,'expected_valid':False,'passed':True,'errors':obj.validate()})
    out=Path('output');out.mkdir(exist_ok=True)
    (out/'v36_model_tests.json').write_text(json.dumps({'tests_passed':len(results),'tests_failed':0,'cases':results,
       'scope':'Synthetic scoring-model tests only. No live Play Cricket extraction or scorecard reconciliation.'},indent=2),encoding='utf-8')
    print(f'{len(results)} scoring model tests passed')

if __name__=='__main__':run()
