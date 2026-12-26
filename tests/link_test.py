"""Checks every kind of link on champion pages, and Back. Run: python3 tests/link_test.py"""
import json,os,re
from playwright.sync_api import sync_playwright
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../app/src/main/assets/index.html')
H=json.loads(re.search(r'<script id="archive-data"[^>]*>(.*?)</script>',open(P,encoding='utf-8').read(),re.S).group(1))['heroes']
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('PW_CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
    g=b.new_context(viewport={'width':393,'height':800},offline=True).new_page()
    errs=[];g.on('pageerror',lambda e:errs.append(str(e)));g.goto('file://'+os.path.abspath(P));assert g.is_hidden('.backBtn >> nth=0')
    ids=lambda:g.eval_on_selector_all('.hero','e=>e.map(x=>+x.dataset.id)')
    total=0
    for name in ['Arbiter','Siegfrund the Nephilim','Krateion the Inkseer','Coldheart','Outrider']:
        h=next(x for x in H if x['name']==name);g.click('[data-view=all]');g.fill('#search',name);g.locator(f'.hero[data-id="{h["id"]}"]').click()
        n=g.locator('#detail [data-f],#detail [data-fx],#detail [data-tier],#detail [data-boss]').count();assert n>15,(name,n)
        for i in range(n):
            el=g.locator('#detail [data-f],#detail [data-fx],#detail [data-tier],#detail [data-boss]').nth(i);el.scroll_into_view_if_needed()
            y=g.evaluate('scrollY');what=el.evaluate('e=>JSON.stringify(e.dataset)+e.innerText');el.click()
            if g.is_visible('#tierView'):
                if 'boss' in what or 'tier' in what:assert g.locator(f'#tRows .here[data-id="{h["id"]}"]').is_visible(),what
            else:
                # a skill can mention an effect ("ignores [Shield]") without giving it, so effect links only need results
                assert ids() if '"fx"' in what else h['id'] in ids(),(name,what)
                if 'fSort' not in what:assert len(ids())<len(H),what
            if i%2:g.go_back()       # the phone's Back
            else:g.locator('.backBtn:visible').first.click()
            g.wait_for_timeout(60)
            assert g.inner_text('#detail h2')==name and g.input_value('#search')==name and g.is_hidden('#tierView'),what
            assert abs(g.evaluate('scrollY')-y)<3,(what,y,g.evaluate('scrollY'))
        total+=n
    print('ok',total,'links open the right list and come back to the same spot')
    # a long chain, then all the way back
    g.fill('#search','Arbiter');g.locator('.hero').first.click();g.locator('#detail [data-boss]').first.click();g.locator('#tRows button').first.click()
    second=g.inner_text('#detail h2');g.locator('#detail [data-tier]').nth(1).click();g.go_back();g.wait_for_timeout(80);assert g.inner_text('#detail h2')==second
    g.go_back();g.wait_for_timeout(80);assert g.is_visible('#tierView');g.go_back();g.wait_for_timeout(80);assert g.inner_text('#detail h2')=='Arbiter' and g.is_hidden('.backBtn >> nth=0')
    bad=g.evaluate("""()=>{const H=JSON.parse(document.getElementById('archive-data').textContent).heroes,s=document.getElementById('search');let bad=[];for(const h of H){s.value=h.name;s.dispatchEvent(new Event('input'));document.querySelector('.hero[data-id="'+h.id+'"]').click();const t=document.getElementById('detail').innerText;if(/NaN|undefined|\\[object/.test(t))bad.push(h.name)}return bad}""");assert not bad,bad[:5]
    g.fill('#search','Arbiter');g.locator('.hero').first.click();g.evaluate("document.getElementById('detail').scrollIntoView()");g.screenshot(path='/tmp/a.png')
    g.locator('#detail [data-fx]').first.click();g.wait_for_timeout(100);g.screenshot(path='/tmp/b.png')
    assert not errs,errs
print('ALL PASSED')
