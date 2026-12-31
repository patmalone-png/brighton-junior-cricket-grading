"""V4.3 row-local event parser with separate striker and dismissed player.

Only the dismissal headline is used for wicket-event scoring. Cumulative
batting-summary panels are never counted as runs on the wicket delivery.
"""
import re
from collections import Counter

DISMISSALS={'run out':'RUN_OUT','caught':'CAUGHT','bowled':'BOWLED','lbw':'LBW','stumped':'STUMPED','hit wicket':'HIT_WICKET'}
BOWLER_WICKETS={'CAUGHT','BOWLED','LBW','STUMPED','HIT_WICKET'}
WICKET_RE=re.compile(r'Out!\s*(Run Out|Caught|Bowled|LBW|Stumped|Hit Wicket)\.\s*(.*?)\s+to\s+(.*?)\s*:\s*(.*?)\s+dismissed\b',re.I|re.S)
NORMAL_RE=re.compile(r'\b(.+?)\s+to\s+(.+?)\s*:\s*(.+)$',re.I)

def base(label,bowler,striker,dismissed=None,dismissal=None):
    return {'label':label,'bowler':bowler.strip(),'striker':striker.strip(),
            'dismissed_player':dismissed.strip() if dismissed else None,
            'dismissal':dismissal,'bowler_wicket':dismissal in BOWLER_WICKETS,
            'dismissed_is_striker':(dismissed.strip().casefold()==striker.strip().casefold()) if dismissed else None,
            'batter_runs':None,'wide_extras':None,'no_ball_extras':None,
            'byes':None,'leg_byes':None,'team_runs':None,'legal':None,'confidence':'PARTIAL'}

def parse(row):
    label=row.get('label','');raw=row.get('text','')
    # A wicket headline can coexist with an entirely separate player summary.
    match=WICKET_RE.search(raw)
    if match:
        dismissal=DISMISSALS[match.group(1).lower()]
        bowler,striker,detail=match.group(2,3,4)
        # Detail is only the phrase before "dismissed", not summary statistics.
        # In '1 run, I Azar dismissed', the last comma separates runs from player.
        scored=re.fullmatch(r'\s*(\d+)\s+runs?\s*,\s*(.+?)\s*',detail,re.I|re.S)
        if scored:
            runs=int(scored.group(1));dismissed=scored.group(2)
        else:
            dismissed=detail.strip();runs=None
        event=base(label,bowler,striker,dismissed,dismissal)
        # Only explicit batter-run wording is credited to striker.
        if runs is not None and dismissal=='RUN_OUT':
            event.update(batter_runs=runs,wide_extras=0,no_ball_extras=0,byes=0,
                         leg_byes=0,team_runs=runs,legal=True,confidence='PROVISIONAL')
        elif dismissal!='RUN_OUT':
            # Standard caught/bowled/LBW/stumped wicket; verify against scorecard.
            event.update(batter_runs=0,wide_extras=0,no_ball_extras=0,byes=0,
                         leg_byes=0,team_runs=0,legal=True,confidence='PROVISIONAL')
        return event,None
    # For ordinary delivery, take only the first bowler-to-batter line.
    lines=[x.strip() for x in raw.splitlines() if x.strip()]
    pair=next((NORMAL_RE.search(x) for x in lines if NORMAL_RE.search(x)),None)
    if not pair:return None,'missing_delivery_pair'
    bowler,striker,desc=pair.groups();tokens=[re.sub(r'\s+','',x.lower()) for x in desc.split(',')]
    event=base(label,bowler,striker)
    parts={'batter_runs':0,'wide_extras':0,'no_ball_extras':0,'byes':0,'leg_byes':0}
    types=[]
    for t in tokens:
        if t in ('norun','dotball'):types.append('DOT')
        elif re.fullmatch(r'\d+runs?',t):parts['batter_runs']+=int(re.match(r'\d+',t).group());types.append('BAT')
        elif re.fullmatch(r'\d+wd',t):parts['wide_extras']+=int(t[:-2]);types.append('WIDE')
        elif re.fullmatch(r'\d+nb',t):parts['no_ball_extras']+=int(t[:-2]);types.append('NO_BALL')
        elif re.fullmatch(r'\d+lb',t):parts['leg_byes']+=int(t[:-2]);types.append('LEG_BYE')
        elif re.fullmatch(r'\d+b',t):parts['byes']+=int(t[:-1]);types.append('BYE')
        else:return None,'unsupported_scoring_token'
    if 'WIDE' in types and len(types)>1:return None,'wide_combination_unverified'
    if 'NO_BALL' in types:
        if parts['no_ball_extras']!=1 or 'DOT' in types or 'WIDE' in types:return None,'invalid_no_ball_combination'
        if parts['batter_runs'] and (parts['byes'] or parts['leg_byes']):return None,'mixed_bat_and_nonbat_runs'
        legal=False
    else:legal='WIDE' not in types
    if len(types)>1 and 'NO_BALL' not in types:return None,'unsupported_combination'
    event.update(**parts,team_runs=sum(parts.values()),legal=legal,confidence='PROVISIONAL')
    return event,None

def summarise(rows):
    events=[];issues=[]
    for seq,row in enumerate(rows,1):
        item,error=parse(row)
        if error:issues.append({'sequence':seq,'label':row.get('label'),'reason':error})
        else:events.append({'sequence':seq,**item})
    return {'detected':len(rows),'classified':len(events),'unresolved':issues,'events':events,
            'known_team_runs':sum(x['team_runs'] for x in events if x['team_runs'] is not None),
            'unknown_run_events':sum(x['team_runs'] is None for x in events),
            'legal_deliveries_known':sum(x['legal'] is True for x in events),
            'bowler_wickets':sum(x['bowler_wicket'] for x in events),
            'dismissal_types':dict(Counter(x['dismissal'] for x in events if x['dismissal']))}
