"""SECA configurable match rules and conservative innings termination checks."""
from dataclasses import dataclass
@dataclass(frozen=True)
class Rules:
    scheduled_overs:int=20
    wicket_limit:int=10
    max_attempts:int=8
    final_over_six_legal:bool=True
    chase_may_continue:bool=True
    retirement_threshold:int|None=None
    return_lowest_score_first:bool=True

def retirement_due(score_before, runs, threshold):
    return threshold is not None and score_before < threshold <= score_before+runs

def assess_end(credited_balls,wickets,score,target=None,batting_second=False,play_continued=False,rules=Rules()):
    if credited_balls<0 or wickets<0 or score<0:raise ValueError('negative match values')
    all_out=wickets>=rules.wicket_limit
    overs_complete=credited_balls>=rules.scheduled_overs*6
    target_reached=batting_second and target is not None and score>target
    # A chase can continue; reaching the target alone cannot prove the innings stopped.
    valid_reason='ALL_OUT' if all_out else 'OVERS_COMPLETE' if overs_complete else 'TARGET_REACHED' if target_reached and not play_continued else None
    return {'all_out':all_out,'overs_complete':overs_complete,'target_reached':target_reached,'valid_end_reason':valid_reason,'overs_recorded':f'{credited_balls//6}.{credited_balls%6}'}
