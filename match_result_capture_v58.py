"""Capture result-labelled page elements without exposing unrelated page text."""
JS=r'''() => [...document.querySelectorAll('h1,h2,h3,h4,p,span,div,[role=status]')].filter(e=>e.children.length<3).map(e=>(e.innerText||'').trim()).filter(t=>t.length>=8&&t.length<180&&(/won by|match drawn|match tied|no result|abandoned/i).test(t)).slice(0,30)'''
def capture(page):
    return page.evaluate(JS)
