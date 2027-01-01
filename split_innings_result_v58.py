"""SECA U12 A/B split-innings consistency audit, pending season-rule confirmation."""
import re

def assess(association, published_winner, published_margin=None, rules_confirmed=False):
    rows=association.get('innings',[])
    result={'association_verified':bool(association.get('verified')),'winner_consistent':False,'margin_verified':False,'verified':False,'rules_confirmed':rules_confirmed,'reason':'Association or rules incomplete'}
    if not result['association_verified'] or len(rows)!=4:return result
    totals={}
    for row in rows:totals[row['team']]=totals.get(row['team'],0)+row['runs']
    if len(totals)!=2:return result
    winner=max(totals,key=totals.get)
    result.update(team_totals=totals,calculated_leader=winner,run_difference=max(totals.values())-min(totals.values()),winner_consistent=(winner.casefold()==str(published_winner).casefold()),reason='Winning margin and current-season rules require independent verification')
    return result
