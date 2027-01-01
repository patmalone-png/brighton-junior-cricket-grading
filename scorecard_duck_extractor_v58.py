"""Extract scorecard tables and preserve duck icon evidence before text flattening."""
JS = r'''() => [...document.querySelectorAll('[data-tab-content="scorecard"] table')].map(t=>[...t.querySelectorAll('tr')].map(tr=>[...tr.querySelectorAll('th,td')].map((c,i)=>{let text=(c.innerText||'').trim();if(i===2&&!text){const icon=c.querySelector('svg,img,[role="img"]');const evidence=icon?[icon.outerHTML,icon.getAttribute('aria-label'),icon.getAttribute('alt'),icon.getAttribute('title')].filter(Boolean).join(' ').toLowerCase():'';if(/duck|🦆/.test(evidence))text='🦆';}return text;})))'''
def extract(page):
    return page.evaluate(JS)
