import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from bowling_v57 import compare as bowling_compare,key
from batting_v58 import batting_compare
from rules_v510 import assess_end
from source_v510 import match_id,extract_summary
from source_probe_v511 import inspect_source
from structure_v512 import inspect_links,inspect_scripts
from row_links_v513 import summarise
from row_audit_v514 import audit as audit_scorecard_rows
from summary_v515 import inspect as inspect_summary_rows
from acceptance_v516 import summary as parse_summary,dismissals,gates as evaluate_gates
from verify_v517 import verify
from verify_v518 import inspect as inspect_v518
from match_structure_v519 import detect as detect_match_structure
from source_mapping_v5191 import inspect as inspect_mapping
from parent_probe_v5192 import summarise as summarise_parents
from tab_mapping_v5193 import analyse as analyse_tabs
from selector_probe_v5194 import summarise as summarise_selectors
from full_match_v520 import inventory,candidates
from match_capture_v520 import summarise as summarise_match
from occurrences_v5201 import parse as parse_occurrences
from score_elements_v5202 import summarise as summarise_score_elements
from score_context_v5203 import inspect as inspect_score_context
from match_acceptance_v5204 import evaluate as evaluate_match
from full_match_extractor import summarise as summarise_full_match
from fieldset_probe import summarise as summarise_fieldsets
from switch_probe import report as switch_report
from four_innings import summarise as summarise_four
from per_innings_reconcile import reconcile as reconcile_each
from ball_tab_capture import summarise as capture_ball_tabs
from consolidated_numeric import reconcile as reconcile_all
from player_identity_v58 import assess as assess_player_identity
from performance_attribution_v58 import audit as audit_performance_attribution
from individual_statistics_v58 import verify as match_performance
from fielding_attribution_v2 import audit as audit_fielding_v2
from verification_gate_v58 import assess as assess_verification_gate
from match_result_v58 import verify as verify_match_result
from match_team_association_v58 import associate as associate_teams
from stage2_integration_v58 import apply as apply_stage2
from scoring_error_exception_v58 import apply as apply_scoring_exception
from continuation_reconciliation_v58 import reconcile as reconcile_continuation
from dismissal_continuity_v58 import audit as audit_dismissal_continuity
from luca_zero_not_out_v58 import apply as apply_luca_status
from match_result_capture_v58 import capture as capture_match_result
from scorecard_duck_extractor_v58 import extract as extract_duck_tables
from batting_uuid_trace_v58 import trace as trace_batting_uuid
URL='https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north'
def main():
 out=Path('output');out.mkdir(exist_ok=True)
 with sync_playwright() as p:
  browser=p.chromium.launch(headless=True);page=browser.new_page()
  try:
   r=page.goto(URL+'?tab=ball-by-ball',wait_until='domcontentloaded',timeout=45000);page.wait_for_timeout(3000);b=r.status if r else None
   sections=page.evaluate('''() => [...document.querySelectorAll('article')].map(a=>[...a.querySelectorAll('ul > li')].map(li=>{const label=[...li.querySelectorAll('span')].map(x=>(x.textContent||'').trim()).find(x=>/^\d{1,3}[.]\d{1,2}$/.test(x));return label?{label,text:li.innerText||''}:null}).filter(Boolean)).filter(x=>x.length)''') if b==200 else []
   r=page.goto(URL+'?tab=scorecard',wait_until='domcontentloaded',timeout=45000);page.wait_for_timeout(3000);s=r.status if r else None
   published_result_candidates=capture_match_result(page) if s==200 else []
   selector_evidence=page.evaluate("""() => [...document.querySelectorAll('button,select,option,[role=tab],[role=combobox],[role=option],[aria-selected],[aria-expanded]')].slice(0,100).map(e=>({tag:e.tagName.toLowerCase(),role:e.getAttribute('role'),selected:e.getAttribute('aria-selected'),expanded:e.getAttribute('aria-expanded'),controls:e.getAttribute('aria-controls'),has_innings_word:/innings|1st|2nd|3rd|4th/i.test(e.innerText||''),score_pattern:/\b\d{1,2}\s*\/\s*\d{1,3}\b/.test(e.innerText||'')}))""") if s==200 else []
   tab_evidence=page.evaluate("""() => [...document.querySelectorAll('[data-tab-content],[role=tabpanel]')].map(e=>({tab_content:e.getAttribute('data-tab-content'),id:e.id||null,aria_controls:e.getAttribute('aria-controls'),aria_labelledby:e.getAttribute('aria-labelledby'),tables:e.querySelectorAll('table').length}))""") if s==200 else []
   parent_evidence=page.evaluate("""() => [...document.querySelectorAll('table')].map(t=>{let a=t,p=[],keys=[];for(let i=0;i<6&&a;i++,a=a.parentElement){p.push(a.tagName.toLowerCase());keys.push(...a.getAttributeNames().filter(k=>!k.startsWith('on')))}return {ancestor_tags:p,attribute_names:[...new Set(keys)],score_patterns:((t.parentElement?.innerText||'').match(/\b\d{1,2}\s*\/\s*\d{1,3}\b/g)||[]).length}})""") if s==200 else []
   scorecard_elements=page.evaluate("""() => [...document.querySelectorAll('h1,h2,h3,h4,button,[role=tab],[role=option]')].map(e=>({tag:e.tagName.toLowerCase(),role:e.getAttribute('role'),text:(e.innerText||'').trim().slice(0,150),links:[...e.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))}))""") if s==200 else []
   switch_samples=[]; four_samples=[]; per_innings_samples=[]; ball_tab_samples=[]; numeric_samples=[]; original_index=0
   if s==200:
    radios=page.locator('fieldset input[type="radio"]')
    if radios.count()==4:
     original_index=next((i for i in range(4) if radios.nth(i).is_checked()),0)
     for i in range(4):
      radios.nth(i).check(force=True);page.wait_for_timeout(800)
      switch_samples.append({'index':i,'score':page.locator('fieldset label').nth(i).inner_text()[:40], 'table':page.locator('[data-tab-content="scorecard"]').inner_text()})
      per_innings_samples.append({'index':i,'published_runs':int(__import__('re').search(r'(\d{1,2})[-/](\d{1,3})',switch_samples[-1]['score']).group(2)),'tables':extract_duck_tables(page)})
      per_innings_samples[-1]['identity_rows']=page.evaluate("""() => [...document.querySelectorAll('[data-tab-content=scorecard] table')].flatMap((t,ti)=>[...t.querySelectorAll('tr')].slice(1).map(tr=>({table:ti,cells:[...tr.querySelectorAll('th,td')].map((c,i)=>{let v=(c.innerText||'').trim();if(i===2&&!v){const icon=c.querySelector('svg,img,[role=img]');const evidence=icon?[icon.outerHTML,icon.getAttribute('aria-label'),icon.getAttribute('alt'),icon.getAttribute('title')].filter(Boolean).join(' ').toLowerCase():'';if(/duck|🦆/.test(evidence))v='🦆';}return v;}),links:[...tr.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))})))""")
      per_innings_samples[-1]['fall_of_wickets']=page.evaluate(r"""() => {const p=document.querySelector('[data-tab-content=scorecard]');if(!p)return [];const h=[...p.querySelectorAll('h1,h2,h3,h4')].find(e=>/fall of wickets/i.test(e.textContent||''));if(!h)return [];let n=h.nextElementSibling;const lines=[];for(let k=0;n&&k<6;k++,n=n.nextElementSibling){if(/^H[1-4]$/.test(n.tagName))break;lines.push(...(n.innerText||'').split('\n').filter(Boolean));}return lines;}""")
      four_samples.append({'index':i,'label':switch_samples[-1]['score'],'tables':page.locator('[data-tab-content="scorecard"] table').count(),'linked_rows':page.locator('[data-tab-content="scorecard"] tr:has(a[href*="/player/"])').count(),'signature':switch_samples[-1]['table']})
     page.locator('[role="tab"][aria-controls="tab-content-ball-by-ball"]').click()
     page.wait_for_timeout(900)
     for i in range(4):
      radios=page.locator('fieldset input[type="radio"]')
      radios.nth(i).check(force=True)
      page.wait_for_timeout(900)
      data=page.evaluate("""() => {const p=document.querySelector('[data-tab-content="ball-by-ball"]');if(!p)return {count:0,text:''};const articles=[...p.querySelectorAll('article')];const lis=articles.flatMap(a=>[...a.querySelectorAll('ul > li')]);return {count:lis.length,text:p.innerText||''}}""")
      ball_tab_samples.append({'index':i,**data})
      delivery_sections=page.evaluate("""() => [...document.querySelectorAll('[data-tab-content=ball-by-ball] article')].map(a=>[...a.querySelectorAll('ul > li')].map(li=>{const label=[...li.querySelectorAll('span')].map(x=>(x.textContent||'').trim()).find(x=>/^\d{1,3}[.]\d{1,2}$/.test(x));return label?{label,text:li.innerText||''}:null}).filter(Boolean)).filter(x=>x.length)""")
      numeric_samples.append({'index':i,'sections':delivery_sections,'tables':[]})
     page.locator('[role="tab"][aria-controls="tab-content-scorecard"]').click()
     radios=page.locator('fieldset input[type="radio"]')
     radios.nth(original_index).check(force=True)
   fieldset_evidence=page.evaluate(r"""() => [...document.querySelectorAll('fieldset')].map(f=>({inputs:f.querySelectorAll('input').length,checked:f.querySelectorAll('input:checked').length,labels:f.querySelectorAll('label').length,score_labels:[...f.querySelectorAll('label')].filter(l=>/\d{1,2}[-/]\d{1,3}/.test(l.textContent||'')).length}))""") if s==200 else []
   full_match_containers=page.evaluate(r"""() => [...document.querySelectorAll('span,div,p,li')].filter(e=>e.children.length<3 && /^\s*\d{1,2}[-/]\d{1,3}\s*$/.test(e.textContent||'')).slice(0,80).map(e=>{let a=e,tags=[];for(let i=0;i<5&&a;i++,a=a.parentElement)tags.push(a.tagName.toLowerCase());return {score:(e.textContent||'').trim(),ancestor_tags:tags,nearby_tables:e.parentElement?.querySelectorAll('table').length||0,player_link_count:e.parentElement?.querySelectorAll('a[href*="/player/"]').length||0}})""") if s==200 else []
   score_context=page.evaluate("""() => [...document.querySelectorAll('span,div,p,li')].filter(e=>e.children.length<3 && /^\s*\d{1,2}[-/]\d{1,3}\s*$/.test(e.textContent||'')).slice(0,80).map(e=>({score:(e.textContent||'').trim(),tag:e.tagName.toLowerCase(),parent:e.parentElement?.tagName.toLowerCase(),team:null}))""") if s==200 else []
   score_elements=page.evaluate("""() => [...document.querySelectorAll('span,div,p,li,button')].filter(e=>e.children.length<5).map(e=>({tag:e.tagName.toLowerCase(),parent_tag:e.parentElement?.tagName.toLowerCase(),text:(e.innerText||'').trim().slice(0,100),team_context:false})).filter(e=>/\d{1,2}[-/]\d{1,3}/.test(e.text)).slice(0,100)""") if s==200 else []
   match_labels=page.evaluate("""() => [...document.querySelectorAll('button,a,[role=tab]')].map(e=>(e.innerText||'').trim()).filter(t=>/\b(?:1st|2nd|3rd|4th)\b/i.test(t)&&/\d{1,2}[-/]\d{1,3}/.test(t)).slice(0,20)""") if s==200 else []
   scorecard_html=page.content();scorecard_text=page.locator('body').inner_text()
   tables=page.evaluate('''() => [...document.querySelectorAll('table')].map(t=>[...t.querySelectorAll('tr')].map(tr=>[...tr.querySelectorAll('th,td')].map(c=>(c.innerText||'').trim())))''') if s==200 else []
   row_links=page.evaluate("""() => [...document.querySelectorAll('table')].map((t,ti)=>[...t.querySelectorAll('tr')].slice(1).map(tr=>({table:ti,cells:[...tr.querySelectorAll('th,td')].map(c=>(c.innerText||'').trim()),links:[...tr.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))}))).flat()""") if s==200 else []
   link_hrefs=page.evaluate("() => [...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))") if s==200 else []
   scripts=page.evaluate("""() => [...document.querySelectorAll('script[type="application/ld+json"]')].map(x=>{try{return JSON.parse(x.textContent)}catch(e){return null}}).filter(Boolean)""") if s==200 else []
   duck_names=page.evaluate('''() => {const t=document.querySelector('table');return t?[...t.querySelectorAll('tr')].slice(1).map(tr=>{const c=[...tr.querySelectorAll('th,td')];return c.length>3 && !(c[2].innerText||'').trim() && c[2].querySelector('svg') && /^\\d+$/.test((c[3].innerText||'').trim())?(c[0].innerText||'').trim():null}).filter(Boolean):[]}''') if s==200 else []
  finally:browser.close()
 report={'version':'5.19.3','http_status':{'ball_by_ball':b,'scorecard':s},'status':'ACCESS_FAILED' if b!=200 or s!=200 else 'REVIEW_REQUIRED','match_accepted':False}
 if report['status']!='ACCESS_FAILED':
  bowling=bowling_compare(sections,tables);batting=batting_compare(sections,tables,{key(n) for n in duck_names})
  bowling_ok=bool(bowling['comparisons']) and all(all(v==0 for v in x['differences'].values()) and x['unknown']==0 for x in bowling['comparisons'])
  report.update({'delivery_attempts':sum(map(len,sections)),'bowling':bowling,'batting':batting,'gates':{'bowling_numerical':bowling_ok,'batting_numerical':batting['runs_reconciled'] and batting['balls_reconciled'],'innings_identity':False,'stable_player_ids':False,'extras_total':False,'wickets_total':False},'blocking_gaps':['Verified innings and player IDs','Published extras and innings-total extraction','Dismissal reconciliation']})
 if report['status']!='ACCESS_FAILED':
  bc=bowling['comparisons'];ac=batting['comparisons']
  totals={'batted_runs':sum(x['calculated']['batted_runs'] for x in bc),'runs_conceded':sum(x['calculated']['runs_conceded'] for x in bc),'wides':sum(x['calculated']['wides'] for x in bc),'no_balls':sum(x['calculated']['no_balls'] for x in bc),'byes':sum(x['byes'] for x in bc),'leg_byes':sum(x['leg_byes'] for x in bc),'batting_runs':sum(x['calculated_runs'] for x in ac),'bowler_wickets':sum(x['calculated']['wickets'] for x in bc)}
  totals['calculated_innings_total']=totals['batting_runs']+totals['wides']+totals['no_balls']+totals['byes']+totals['leg_byes']
  totals['bowling_bridge']=totals['runs_conceded']+totals['byes']+totals['leg_byes']
  report['innings_audit']={'calculated':totals,'internal_arithmetic_pass':totals['calculated_innings_total']==totals['bowling_bridge'] and totals['batting_runs']==totals['batted_runs'],'published_innings_total':None,'published_wickets':None,'published_extras':None,'source_match_and_innings_ids':None,'verified_player_ids':None}
  report['gates']['extras_total']=False
  report['gates']['wickets_total']=False
  report['blocking_gaps']=['Published innings total, extras and wickets not independently extracted','Stable player IDs and innings identity not independently verified']
 if report['status']!='ACCESS_FAILED':
  audit=report['innings_audit'];report['source_probe']=inspect_source(scorecard_html,scorecard_text);report['structure_probe']={'links':inspect_links(link_hrefs),'scripts':inspect_scripts(scripts),'scorecard_row_links':summarise(row_links),'scorecard_row_audit':audit_scorecard_rows(row_links),'summary_row_probe':inspect_summary_rows(row_links)};source=extract_summary(' '.join(' '.join(row) for table in tables for row in table))
  audit['published_innings_total']=source['published_total']
  audit['published_wickets']=source['published_wickets']
  audit['source_match_and_innings_ids']={'match_id':match_id(URL),'innings_id':None}
  audit['source_total_match']=source['published_total']==audit['calculated']['calculated_innings_total'] if source['published_total'] is not None else None
  # Wickets include run-outs and other non-bowler dismissals; do not infer them from bowler wickets.
  audit['completion_assessment']=assess_end(sum(x['credited'] for x in bc),audit['calculated']['bowler_wickets'],audit['calculated']['calculated_innings_total'])
  report['gates']['extras_total']=bool(audit['source_total_match']) and False # source extras breakdown still unverified
  report['gates']['innings_identity']=False
  report['gates']['wickets_total']=False
  report['gates']['stable_player_ids']=False
 if report['status']!='ACCESS_FAILED':
  source_summary=parse_summary(row_links)
  outs=dismissals(sections)
  acceptance=evaluate_gates(report['innings_audit']['calculated'],source_summary,outs,report['gates']['batting_numerical'],report['gates']['bowling_numerical'])
  report['published_summary_reconciliation']={'source':source_summary,'dismissals':outs,'acceptance':acceptance}
  report['status']=acceptance['status']
  report['match_accepted']=acceptance['match_accepted']
 if report['status']!='ACCESS_FAILED':
  report['v517_verification']=verify(row_links,sections,match_id(URL))
  report['v518_verification']=inspect_v518(row_links,scorecard_text)
  report['v519_match_structure']=detect_match_structure(scorecard_text)
  report['v5191_source_mapping']=inspect_mapping(scorecard_elements)
  report['v5192_parent_structure']=summarise_parents(parent_evidence)
  report['v5193_tab_mapping']=analyse_tabs(tab_evidence)
  report['v5194_innings_selector']=summarise_selectors(selector_evidence)
  report['v520_full_match']=inventory([],match_id(URL),round_number=None)
  report['v520_full_match']['score_candidates']=candidates(scorecard_text)
  report['v520_match_capture']=summarise_match(match_labels)
  report['v5201_occurrences']=parse_occurrences(match_labels)
  report['v5202_score_elements']=summarise_score_elements(score_elements)
  report['v5203_score_context']=inspect_score_context(score_context)
  report['v5204_match_acceptance']=evaluate_match({},[])
  report['full_match_extraction']=summarise_full_match(full_match_containers)
  report['fieldset_selection_probe']=summarise_fieldsets(fieldset_evidence)
  report['fieldset_switching']=switch_report(switch_samples,original_index) if switch_samples else {'switching_tested':False,'status':'REVIEW_REQUIRED'}
  report['four_innings']=summarise_four(four_samples)
  report['per_innings_reconciliation']=reconcile_each(per_innings_samples)
  report['ball_tab_capture']=capture_ball_tabs(ball_tab_samples)
  for item in numeric_samples:
   idx=item['index']
   item['tables']=per_innings_samples[idx]['tables'] if idx<len(per_innings_samples) else []
  report['consolidated_numerical']=reconcile_all(numeric_samples)
  report['batting_uuid_trace']={'innings':[trace_batting_uuid(x.get('identity_rows',[]),numeric_samples[x['index']]['sections'],match_id(URL),x['index']) for x in per_innings_samples]}
  report['player_performance_matching']={'innings':[match_performance(x.get('identity_rows',[]),numeric_samples[x['index']]['sections'],match_id(URL),x['index']) for x in per_innings_samples],'verified':False}
  report['fielding_attribution']={'innings':[audit_fielding_v2(x.get('identity_rows',[]),x.get('fall_of_wickets',[]),match_id(URL),x['index']) for x in per_innings_samples],'verified':False}
  report['fielding_attribution']['verified']=len(report['fielding_attribution']['innings'])==4 and all(i.get('complete') is True for i in report['fielding_attribution']['innings'])
  report['verification_gate_v58']=assess_verification_gate(report)
  report['team_innings_association']=associate_teams([x['score'] for x in switch_samples])
  report=apply_stage2(report,[x['score'] for x in switch_samples], 'McKinnon U12 1' if any('McKinnon U12 1 won' in t for t in published_result_candidates) else '')
  report['match_result_verification']=verify_match_result(published_result_candidates[0] if len(set(published_result_candidates))==1 else '',report.get('per_innings_reconciliation',{}).get('innings',[]))
  report=apply_scoring_exception(report,match_id(URL))
  report['continuation_reconciliation']=reconcile_continuation(report)
  report['dismissal_continuity']=audit_dismissal_continuity(report)
  report=apply_luca_status(report,match_id(URL))
  report['performance_attribution']={'innings':[audit_performance_attribution(x.get('identity_rows',[]),numeric_samples[x['index']]['sections'],match_id(URL),x['index']) for x in per_innings_samples],'verified':False}
  report['player_identity_inventory']={'innings':[{'index':x['index'],**assess_player_identity(x.get('identity_rows',[]),match_id(URL),str(x['index']))} for x in per_innings_samples]}
 report['privacy']='No player names or raw delivery text exported.'  
 (out/'v58_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
if __name__=='__main__':main()
