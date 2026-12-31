"""Conservative row-local Play Cricket scoring parser.

Supports simple runs, byes, leg-byes, wides, no-balls, combined bat runs +
no-ball, and common dismissal headlines. Unknown combinations remain unresolved.
"""
import re
from collections import Counter

DISMISSALS = {
    'run out':'RUN_OUT', 'caught':'CAUGHT', 'bowled':'BOWLED',
    'lbw':'LBW', 'stumped':'STUMPED', 'hit wicket':'HIT_WICKET',
    'obstructing the field':'OBSTRUCTING_FIELD',
    'hit the ball twice':'HIT_BALL_TWICE',
}
BOWLER_WICKETS={'CAUGHT','BOWLED','LBW','STUMPED','HIT_WICKET'}

def parse_row(row):
    text=' '.join(row.get('text','').split())
    label=row.get('label')
    # Dismissal banners do not use the standard `Bowler to Batter : 1 run` syntax.
    wicket=re.search(r'Out!\s*(Run Out|Caught|Bowled|LBW|Stumped|Hit Wicket|Obstructing the Field|Hit the Ball Twice)\.',text,re.I)
    if wicket:
        dismissal=DISMISSALS[wicket.group(1).lower()]
        # Require a single unambiguous wicket headline and no other score token.
        if re.search(r'\b\d+\s*(?:runs?|wd|nb|lb|b)\b',text,re.I):
            return None,'wicket_with_additional_scoring_unverified'
        return {'label':label,'kind':'WICKET','legal':True,'batter_runs':0,
                'byes':0,'leg_byes':0,'wide_extras':0,'no_ball_extras':0,
                'dismissal':dismissal,'bowler_wicket':dismissal in BOWLER_WICKETS,
                'team_runs':0,'confidence':'PROVISIONAL'},None
    m=re.search(r'\bto\b.+?\s*:\s*(.+)$',text,re.I)
    if not m: return None,'player_pair_or_result_missing'
    desc=m.group(1).strip().lower()
    tokens=[x.strip() for x in desc.split(',')]
    parts={'batter_runs':0,'byes':0,'leg_byes':0,'wide_extras':0,'no_ball_extras':0}
    kinds=[]
    for token in tokens:
        t=re.sub(r'\s+','',token)
        if t in ('norun','dotball'):
            kinds.append('DOT')
        elif re.fullmatch(r'\d+runs?',t):
            parts['batter_runs']+=int(re.match(r'\d+',t).group());kinds.append('BAT')
        elif re.fullmatch(r'\d+wd',t):
            parts['wide_extras']+=int(t[:-2]);kinds.append('WIDE')
        elif re.fullmatch(r'\d+nb',t):
            parts['no_ball_extras']+=int(t[:-2]);kinds.append('NO_BALL')
        elif re.fullmatch(r'\d+lb',t):
            parts['leg_byes']+=int(t[:-2]);kinds.append('LEG_BYE')
        elif re.fullmatch(r'\d+b',t):
            parts['byes']+=int(t[:-1]);kinds.append('BYE')
        else:
            return None,'unknown_scoring_token'
    if 'WIDE' in kinds and len(kinds)>1:
        return None,'wide_combination_unverified'
    if 'NO_BALL' in kinds:
        if parts['no_ball_extras']!=1 or 'DOT' in kinds or 'WIDE' in kinds:
            return None,'no_ball_combination_unverified'
        if parts['batter_runs'] and (parts['byes'] or parts['leg_byes']):
            return None,'bat_and_nonbat_runs_conflict'
        legal=False;kind='NO_BALL_COMBINED' if len(kinds)>1 else 'NO_BALL'
    elif 'WIDE' in kinds:
        legal=False;kind='WIDE'
    else:
        if len(kinds)!=1:
            return None,'multiple_legal_run_categories_unverified'
        legal=True;kind=kinds[0]
    total=sum(parts.values())
    return {'label':label,'kind':kind,'legal':legal,**parts,
            'dismissal':None,'bowler_wicket':False,'team_runs':total,
            'confidence':'PROVISIONAL'},None

def summarise(rows):
    accepted=[];issues=[]
    for seq,row in enumerate(rows,1):
        event,error=parse_row(row)
        if error:issues.append({'sequence':seq,'label':row.get('label'),'reason':error})
        else:accepted.append({'sequence':seq,**event})
    counts=Counter(x['kind'] for x in accepted)
    return {'delivery_rows':len(rows),'mapped':len(accepted),'unresolved':issues,
            'classification_counts':dict(counts),
            'provisional_runs':sum(x['team_runs'] for x in accepted),
            'provisional_legal_deliveries':sum(x['legal'] for x in accepted),
            'provisional_bowler_wickets':sum(x['bowler_wicket'] for x in accepted),
            'events':accepted}
