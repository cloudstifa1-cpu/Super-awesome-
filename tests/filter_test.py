"""Checks the filter against the champion data itself. Run: python3 tests/filter_test.py"""
import json,os,re
from playwright.sync_api import sync_playwright
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../app/src/main/assets/index.html')
t=open(P,encoding='utf-8').read()
H=json.loads(re.search(r'<script id="archive-data"[^>]*>(.*?)</script>',t,re.S).group(1))['heroes']
sk=lambda f:{h['id'] for h in H if any(f(s) for s in h['skills'])}
aoe=lambda s:bool(re.search(r'(^|[.\n]\s*)attacks? all enemies',s['description'],re.I))
st=lambda s,n,t=None,c=0:any(any(z['name'].startswith(n) for z in e['statuses']) and (not t or e['target']['key']==t) and (e['chance_booked'] or e['chance'] or 100)>=c for e in s['effects'])
fails=0
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('PW_CHROME','/usr/bin/google-chrome'),args=['--no-sandbox'])
    g=b.new_context(viewport={'width':393,'height':800},offline=True).new_page()
    errs=[];g.on('pageerror',lambda e:errs.append(str(e)));g.goto('file://'+os.path.abspath(P));g.click('#filterBtn')
    ids=lambda:{int(x) for x in g.eval_on_selector_all('.hero','e=>e.map(x=>x.dataset.id)')}
    def check(name,want,sets={},effects=(),q=''):
        global fails
        g.click('#fClear')
        for k,v in sets.items(): (g.fill if k.startswith('fMin') else g.select_option)('#'+k,v)
        for e in effects:g.select_option('#fEffect',e)
        if q:g.fill('#search',q)
        got=ids();ok=got==want and len(want)>0;fails+=not ok
        print('ok  ' if ok else 'FAIL',name,len(got),'' if ok else f'wanted {len(want)}')
    check('A1 AoE',sk(lambda s:s['slot']=='A1' and aoe(s)),{'fSlot':'A1','fAtk':'aoe'})
    check('A1 + typed aoe',sk(lambda s:s['slot']=='A1' and aoe(s)),{'fSlot':'A1'},q='aoe')
    dd=lambda s:s['slot']=='A1' and st(s,'Decrease DEF')
    check('A1 Decrease DEF',sk(dd),{'fSlot':'A1'},['Decrease DEF'])
    check('Decrease DEF 60% on all enemies',sk(lambda s:st(s,'Decrease DEF 60%','enemies')),{'fLand':'enemies'},['Decrease DEF 60%'])
    check('...75%+ chance',sk(lambda s:st(s,'Decrease DEF 60%','enemies',75)),{'fLand':'enemies','fChance':'75'},['Decrease DEF 60%'])
    two=lambda s:st(s,'Decrease DEF') and st(s,'Weaken')
    check('two effects, same skill',sk(two),{},['Decrease DEF','Weaken'])
    check('two effects, any skills',sk(lambda s:st(s,'Decrease DEF'))&sk(lambda s:st(s,'Weaken')),{'fMode':'any'},['Decrease DEF','Weaken'])
    check('revive',sk(lambda s:any(e['kind']['key']=='revive' for e in s['effects'])),{},['Revive'])
    check('passive',sk(lambda s:s['passive']),{'fSlot':'passive'})
    check('DEF-based damage',sk(lambda s:any(m['effect']=='damage' and 'DEF' in m['stats'] for m in s['multipliers'])),{'fScale':'DEF'})
    forms=lambda h:h.get('forms') or [h]
    check('SPD 110+ and HP 18000+',{h['id'] for h in H if any(f['stats']['max']['spd']>=110 and f['stats']['max']['hp']>=18000 for f in forms(h))},{'fMin_spd':'110','fMin_hp':'18000'})
    check('S+ in Clan Boss',{h['id'] for h in H if any(l['key']=='clan-boss' and l['tier'] in('S','SS') for l in h['rating']['locations'])},{'fWhere':'clan-boss','fTier':'S'})
    check('SPD aura in Arena',{h['id'] for h in H if h['aura'] and any(p['stat']['key']=='spd' and p['area']['key']=='arena' for p in h['aura']['parts'])},{'fAura':'spd','fArea':'arena'})
    check('Hydra teams',{h['id'] for h in H if any(x['boss']['key']=='hydra' for x in (h['boss_teams'] or {}).get('bosses',[]))},{'fBoss':'hydra'})
    check('Void shards',{h['id'] for h in H if any(x['key']=='void' for x in h['where_to_get']['tags'])},{'fGet':'void'})
    check('rarity + skill together',{h['id'] for h in H if h['rarity']['name']=='Epic'}&sk(lambda s:s['slot']=='A1' and aoe(s)),{'rarity':'Epic','fSlot':'A1','fAtk':'aoe'})
    # every single option in every dropdown gives some champions, unless none exist
    g.click('#fClear');empty=[]
    for i in g.eval_on_selector_all('#fpanel select','e=>e.map(x=>x.id)'):
        if i in('fMode','fSort'):continue
        for v in g.eval_on_selector_all(f'#{i} option','e=>e.map(x=>x.value).filter(Boolean)'):
            g.select_option('#'+i,v)
            if not ids():empty.append((i,v))
            g.click('#fClear')
    print('empty options',empty);fails+=len(empty)
    g.select_option('#fSort','spd');g.locator('.hero').first.click();sp=g.inner_text('#detail');print('fastest:',g.inner_text('#detail h2'))
    g.click('#fClear');assert len(ids())==len(H)
    g.select_option('#fSlot','A1');g.fill('#search','Arbiter');assert 'Arbiter' in g.inner_text('#list')
    g.click('#fClear');g.fill('#search','aoe dec def');print('voice style "aoe dec def":',len(ids()));assert ids()
    g.click('#fClear');g.select_option('#fSlot','A1');g.select_option('#fAtk','aoe');g.select_option('#fEffect','Decrease DEF')
    g.screenshot(path=os.environ.get('SHOT','/tmp/panel.png'),full_page=False)
    g.click('#fShow');g.wait_for_timeout(200);g.screenshot(path=os.environ.get('SHOT2','/tmp/list.png'))
    g.locator('#fchips button').first.click();assert 'Decrease DEF' not in g.inner_text('#fchips')
    g.click('#filterBtn');g.click('#fClear');g.select_option('#rarity','Mythical');g.locator('.hero').first.click();d=g.inner_text('#detail');assert 'Form 2' in d and 'NaN' not in d
    print('page errors',errs);fails+=len(errs)
print('ALL PASSED' if not fails else f'{fails} FAILED');raise SystemExit(bool(fails))
