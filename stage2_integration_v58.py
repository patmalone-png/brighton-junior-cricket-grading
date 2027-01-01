"""Non-mutating Stage 2 overlay for existing report output."""
from match_team_association_v58 import associate
from split_innings_result_v58 import assess

def apply(report, labels, published_winner):
 association=associate(labels)
 report['team_innings_association']=association
 report['split_innings_result_audit']=assess(association,published_winner,published_margin='5 wickets',rules_confirmed=False)
 return report
