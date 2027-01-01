"""Run existing batting/bowling parsers independently on selected innings evidence."""

def reconcile(items):
 from batting_v58 import batting_compare
 from bowling_v57 import compare as bowling_compare
 from acceptance_v516 import dismissals
 out=[]
 for item in items:
  sections=item.get('sections',[]); tables=item.get('tables',[])
  if not sections or not tables:
   out.append({'index':item['index'],'status':'REVIEW_REQUIRED','reason':'Missing delivery or scorecard rows'});continue
  try:
   batting=batting_compare(sections,tables,set())
   bowling=bowling_compare(sections,tables)
   bowler_ok=all(all(v==0 for v in x.get('differences',{}).values()) for x in bowling.get('comparisons',[])) and bool(bowling.get('comparisons'))
   bat_ok=bool(batting.get('runs_reconciled')) and bool(batting.get('balls_reconciled'))
   out.append({'index':item['index'],'attempts':sum(map(len,sections)),'batting_numerical':bat_ok,'batting_runs_reconciled':batting.get('runs_reconciled',False),'batting_balls_reconciled':batting.get('balls_reconciled',False),'batting_unresolved':[{'calculated_runs':c.get('calculated_runs'),'published_runs':c.get('published_runs'),'calculated_balls':c.get('calculated_balls'),'published_balls':c.get('published_balls'),'unknown':c.get('unknown'),'run_difference':c.get('run_difference'),'ball_difference':c.get('ball_difference')} for c in batting.get('comparisons',[]) if c.get('run_difference') is None or c.get('ball_difference') is None or c.get('run_difference') != 0 or c.get('ball_difference') != 0],'batting_differences':[{'run_difference':c.get('run_difference'),'ball_difference':c.get('ball_difference')} for c in batting.get('comparisons',[]) if c.get('run_difference') or c.get('ball_difference')],'batting_players_compared':batting.get('players',0),'bowling_numerical':bowler_ok,'dismissals':dismissals(sections),'status':'REVIEW_REQUIRED','player_identity_verified':False})
  except Exception as exc:
   out.append({'index':item['index'],'status':'REVIEW_REQUIRED','error_type':type(exc).__name__})
 return {'innings':out,'all_accepted':False,'status':'REVIEW_REQUIRED'}
