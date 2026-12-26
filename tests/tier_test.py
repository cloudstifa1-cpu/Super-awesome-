"""Checks the Tier List page against the champion data. Run: python3 tests/tier_test.py"""
import json,os,re
from playwright.sync_api import sync_playwright
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../app/src/main/assets/index.html')
t=open(P,encoding='utf-8').read()
H=json.loads(re.search(r'<script id="archive-data"[^>]*>(.*?)</script>',t,re.S).group(1))['heroes']
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('PW_CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
    g=b.new_context(viewport={'width':393,'height':800},offline=True).new_page()
    errs=[];g.on('pageerror',lambda e:errs.append(str(e)));g.goto('file://'+os.path.abspath(P))
    assert g.get_attribute('#hhTier','href')=='https://hellhades.com/raid/tier-list/'
    assert g.get_attribute('#hhDamage','href')=='https://hellhades.com/raid/damage-tier-list/'
    assert g.is_visible('#hhTier') and g.is_visible('#hhDamage')
    g.screenshot(path='/tmp/t0.png')
    g.click('[data-view=tiers]');assert g.is_hidden('#list') and g.is_visible('#tierView')
    rows=lambda:g.evaluate("Object.fromEntries([...document.querySelectorAll('.tier')].map(d=>[d.className.slice(6),[...d.querySelectorAll('button')].map(x=>+x.dataset.id)]))")
    places=g.eval_on_selector_all('#tWhere option','e=>e.map(x=>x.value)');assert len(places)==28,len(places)
    for w in places:
        g.select_option('#tWhere',w);got=rows()
        if w.startswith('boss:'):
            want=sorted(((x['rank'],h['id']) for h in H for x in (h['boss_teams'] or {}).get('bosses',[]) if x['boss']['key']==w[5:]))
            assert got['U']==[i for _,i in want],w
        else:
            r=lambda h:next(l for l in h['rating']['locations'] if l['key']==w) if w else h['rating']
            for T in ['SS','S','A','B','C','D','E']:
                want=[h for h in H if r(h)['tier']==T];assert set(got.get(T,[]))=={h['id'] for h in want},(w,T)
                sc=[r(next(h for h in H if h['id']==i))['score'] for i in got.get(T,[])];assert sc==sorted(sc,reverse=True)
            assert sum(map(len,got.values()))==len(H)
    print('ok all',len(places),'lists match the data')
    g.select_option('#tWhere','faction-wars');g.select_option('#tFaction','Dwarves');g.select_option('#tRarity','Epic')
    assert sum(map(len,rows().values()))==sum(h['faction']['name']=='Dwarves' and h['rarity']['name']=='Epic' for h in H)
    g.select_option('#tFaction','');g.select_option('#tRarity','');g.select_option('#tWhere','clan-boss');g.screenshot(path='/tmp/t1.png')
    first=g.locator('#tRows button').first;name=first.inner_text().split('\n')[0];first.click();g.wait_for_timeout(200)
    d=g.inner_text('#detail');assert name in d and 'Clan Boss' in d and '← Back' in d
    g.screenshot(path='/tmp/t2.png');g.click('#detail .backBtn');g.wait_for_timeout(150);assert g.is_visible('#tierView') and g.input_value('#tWhere')=='clan-boss'
    # every boss button on a champion page opens that boss's list with the champion highlighted
    g.click('[data-view=all]');g.fill('#search','Arbiter');g.locator('.hero').first.click()
    arb=next(h for h in H if h['name']=='Arbiter');bosses=arb['boss_teams']['bosses'];assert g.locator('.bossBtn').count()==len(bosses)>0
    for x in bosses:
        g.click(f".bossBtn[data-boss='{x['boss']['key']}']")
        assert g.is_visible('#tierView') and g.input_value('#tWhere')=='boss:'+x['boss']['key']
        here=g.locator('#tRows .here');assert here.count()==1 and 'Arbiter' in here.inner_text() and f"#{x['rank']} " in here.inner_text()
        g.screenshot(path='/tmp/b.png');here.click();assert 'Arbiter' in g.inner_text('#detail h2')
    g.locator('.bossBtn').first.scroll_into_view_if_needed();g.screenshot(path='/tmp/a.png');print('ok boss buttons',len(bosses));g.fill('#search','')
    g.click('[data-view=favorites]');assert g.is_hidden('#tierView') and g.is_visible('#list')
    g.click('[data-view=all]');assert g.locator('.hero').count()==len(H)
    assert not errs,errs
print('ALL PASSED')
