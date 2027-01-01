"""Fail-closed innings acceptance, source summary mapping and dismissal audit."""
import re
from bowling_v57 import W

def summary(rows):
    result={'published_total':None,'published_extras':None,'published_wickets':None,'published_overs':None,'extras_components':{},'evidence':[]}
    for row in rows:
        if row.get('links'):continue
        cells=row.get('cells',[]);txt=' '.join(cells).lower()
        nums=[int(x) for c in cells for x in re.findall(r'(?<!\d)\d+(?!\d)',c)]
        if 'extras' in txt and nums:
            result['published_extras']=nums[-1];result['evidence'].append('extras_row')
            if len(nums)==5:result['extras_components']={'wides':nums[0],'no_balls':nums[1],'leg_byes':nums[2],'byes':nums[3]}
        if 'total' in txt and nums:
            result['published_total']=nums[-1];result['evidence'].append('total_row')
            # Other numbers are not assigned without explicit column labels.
    return result

def dismissals(sections):
    counts={'bowler_credited':0,'run_out':0,'other':0,'unparsed':0}
    for sec in sections:
        for row in sec:
            text=row['text']
            if 'Out!' not in text:continue
            m=W.search(text)
            if not m:counts['unparsed']+=1
            elif m.group(1).lower()=='run out':counts['run_out']+=1
            else:counts['bowler_credited']+=1
    counts['total']=counts['bowler_credited']+counts['run_out']+counts['other']
    return counts

def gates(calc,source,outs,bat_ok,bowl_ok,ids_verified=False,innings_verified=False):
    checks={'batting':bool(bat_ok),'bowling':bool(bowl_ok),
       'published_total':source['published_total'] is not None and source['published_total']==calc['calculated_innings_total'],
       'published_extras':source['published_extras'] is not None and source['published_extras']==sum(calc[k] for k in ('wides','no_balls','byes','leg_byes')),
       'extras_breakdown':bool(source['extras_components']) and all(source['extras_components'].get(k)==calc[k] for k in ('wides','no_balls','byes','leg_byes')),
       'dismissal_parsing':outs['unparsed']==0 and outs['bowler_credited']==calc['bowler_wickets'],
       'published_wickets':source['published_wickets'] is not None and source['published_wickets']==outs['total'],
       'player_identity':bool(ids_verified),'innings_identity':bool(innings_verified)}
    return {'checks':checks,'status':'PASS' if all(checks.values()) else 'REVIEW_REQUIRED','match_accepted':all(checks.values())}
