import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from bowling_v57 import compare as bowling_compare,key
from batting_v58 import batting_compare
URL='https://play.cricket.com.au/match/8f0cebd1-bf76-4e66-84a6-16253dc4d68a/mckinnon-u12-1-brighton-u12-2-u12-b-north'
def main():
 out=Path('output');out.mkdir(exist_ok=True)
 with sync_playwright() as p:
  browser=p.chromium.launch(headless=True);page=browser.new_page()
  try:
   r=page.goto(URL+'?tab=ball-by-ball',wait_until='domcontentloaded',timeout=45000);page.wait_for_timeout(3000);b=r.status if r else None
   sections=page.evaluate('''() => [...document.querySelectorAll('article')].map(a=>[...a.querySelectorAll('ul > li')].map(li=>{const label=[...li.querySelectorAll('span')].map(x=>(x.textContent||'').trim()).find(x=>/^\\d{1,3}[.]\\d{1,2}$/.test(x));return label?{label,text:li.innerText||''}:null}).filter(Boolean)).filter(x=>x.length)''') if b==200 else []
   r=page.goto(URL+'?tab=scorecard',wait_until='domcontentloaded',timeout=45000);page.wait_for_timeout(3000);s=r.status if r else None
   tables=page.evaluate('''() => [...document.querySelectorAll('table')].map(t=>[...t.querySelectorAll('tr')].map(tr=>[...tr.querySelectorAll('th,td')].map(c=>(c.innerText||'').trim())))''') if s==200 else []
   duck_names=page.evaluate('''() => {const t=document.querySelector('table');return t?[...t.querySelectorAll('tr')].slice(1).map(tr=>{const c=[...tr.querySelectorAll('th,td')];return c.length>3 && !(c[2].innerText||'').trim() && c[2].querySelector('svg') && /^\\d+$/.test((c[3].innerText||'').trim())?(c[0].innerText||'').trim():null}).filter(Boolean):[]}''') if s==200 else []
  finally:browser.close()
 report={'version':'5.8.1','http_status':{'ball_by_ball':b,'scorecard':s},'status':'ACCESS_FAILED' if b!=200 or s!=200 else 'REVIEW_REQUIRED','match_accepted':False}
 if report['status']!='ACCESS_FAILED':
  bowling=bowling_compare(sections,tables);batting=batting_compare(sections,tables,{key(n) for n in duck_names})
  bowling_ok=bool(bowling['comparisons']) and all(all(v==0 for v in x['differences'].values()) and x['unknown']==0 for x in bowling['comparisons'])
  report.update({'delivery_attempts':sum(map(len,sections)),'bowling':bowling,'batting':batting,'gates':{'bowling_numerical':bowling_ok,'batting_numerical':batting['runs_reconciled'] and batting['balls_reconciled'],'innings_identity':False,'stable_player_ids':False,'extras_total':False,'wickets_total':False},'blocking_gaps':['Verified innings and player IDs','Published extras and innings-total extraction','Dismissal reconciliation']})
 report['privacy']='No player names or raw delivery text exported.'
 (out/'v58_report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
if __name__=='__main__':main()
