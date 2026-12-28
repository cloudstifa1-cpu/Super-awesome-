"""Checks the Abilities page, the meanings under skills, and Back. Run: python3 tests/ability_test.py"""
import json,os,re
from playwright.sync_api import sync_playwright
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../app/src/main/assets/index.html')
H=json.loads(re.search(r'<script id="archive-data"[^>]*>(.*?)</script>',open(P,encoding='utf-8').read(),re.S).group(1))['heroes']
base=lambda n:re.sub(r'\s+[\d.]+%$','',n).lower()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('PW_CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
    g=b.new_context(viewport={'width':393,'height':800},offline=True).new_page()
    errs=[];g.on('pageerror',lambda e:errs.append(str(e)));g.goto('file://'+os.path.abspath(P))
    g.click('[data-view=abilities]');assert g.is_visible('#abilityView') and g.is_hidden('#list') and g.is_hidden('#tierView')
    names=g.eval_on_selector_all('#aRows .ability','e=>e.map(x=>x.dataset.ab)');have={n.lower() for n in names};assert len(have)==len(names)
    # every effect the filter offers has a meaning
    opts=g.eval_on_selector_all('#fEffect option','e=>e.map(x=>x.value).filter(Boolean)')
    miss=sorted({base(o) for o in opts}-have);assert not miss,miss
    row=lambda n:g.locator(f'#aRows .ability[data-ab="{n}"]')
    def look(n):
        g.fill('#aSearch',n);r=row(n)
        if r.get_attribute('open') is None:r.locator('> summary').click()
        return r
    champs=lambda n,t:set(look(n).locator('.abMore',has_text=t).locator('button[data-id] span').evaluate_all("e=>e.map(x=>x.firstChild.textContent)"))
    for n in names:
        r=look(n);x=r.inner_text();assert 'What it does' in x and 'How to counter it' in x and r.locator('li').count(),n
        assert not re.search(r'undefined|NaN|\[object',x),n
    # Stone Skin: the right champions, not ones that only mention it
    ss=champs('Stone Skin','ignore or get past');print('Stone Skin ignorers',len(ss),sorted(ss))
    assert {'Tartarus the Oarsman','Edward Kenway','Uzol of the Jade','Granyt Doorkeep'}<=ss and not {'Ezio Auditore','Modo of the Peal','Arnorn the Shining'}&ss
    assert not {'Aphidus the Hivelord','Pelops the Victor'}&champs('HP Burn','ignore or get past')
    assert 'Konstantin the Dayborn' not in champs('Decrease DEF','ignore or get past')|champs('Leech','ignore or get past')
    g.fill('#aSearch','stoneskin');assert g.eval_on_selector_all('#aRows .ability','e=>e.map(x=>x.dataset.ab)')==['Stone Skin']
    assert 'Thralia, She Who Stands' not in champs('Shield','immune')
    assert {'Hoskarul','Tramaria'}<=champs('Stun','immune')
    x=look('Stone Skin').inner_text();assert 'HP Burn' in x and 'Bomb' in x
    g.screenshot(path='/tmp/ab1.png')
    # counter link -> filtered list -> Back to the same open ability
    row('Stone Skin').locator('[data-fx="HP Burn"]').click();assert g.locator('.hero').count()>20
    g.go_back();g.wait_for_timeout(100);assert g.input_value('#aSearch')=='Stone Skin' and row('Stone Skin').get_attribute('open') is not None
    m=row('Stone Skin').locator('.abMore').first;m.locator('summary').click();m.locator('button').first.click();g.wait_for_timeout(100);assert g.is_visible('#detail h2')
    g.locator('.backBtn:visible').first.click();g.wait_for_timeout(100);assert m.get_attribute('open') is not None
    # search by a word in the meaning, and a miss
    g.fill('#aSearch','yellow border');assert g.locator('#aRows .ability').count()>1
    g.fill('#aSearch','zzzz');assert 'No ability' in g.inner_text('#aRows');g.fill('#aSearch','')
    # meanings under a skill, then the counter page, then Back
    g.click('[data-view=all]');g.fill('#search','Tartarus the Oarsman');g.locator('.hero').first.click()
    d=g.locator('#detail .abMore').filter(has_text='Stone Skin').first;d.locator('summary').click();g.wait_for_timeout(50);d.scroll_into_view_if_needed();g.screenshot(path='/tmp/ab2.png')
    q=d.locator('[data-ability="Stone Skin"]');q.scroll_into_view_if_needed();y=g.evaluate('scrollY');q.click();g.wait_for_timeout(50)
    assert row('Stone Skin').get_attribute('open') is not None and row('Stone Skin').locator('> summary').is_visible()
    g.go_back();g.wait_for_timeout(100);assert g.inner_text('#detail h2')=='Tartarus the Oarsman' and d.get_attribute('open') is not None and abs(g.evaluate('scrollY')-y)<3
    # the other tabs still work after Abilities
    g.click('[data-view=abilities]');g.click('[data-view=tiers]');assert g.is_visible('#tierView') and g.is_hidden('#abilityView')
    g.click('[data-view=all]');assert g.is_visible('#list') and g.is_visible('#hhTier') and g.is_hidden('#abilityView')
    assert g.evaluate('document.documentElement.scrollWidth')<=393 and not errs,errs
print('ALL PASSED')
