# 0.85 "Simpler": no pack countdown, Settings behind the gear, one send sheet, no bests in the games list, tabs that appear.
#   Run from a folder holding lived_store.json, dev root served at http://127.0.0.1:8772/ : python3 qa_simpler85.py app.html en|ja HH:MM
import sys,os,json,datetime as dt,copy,re
QA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','qa'); sys.path.insert(0,QA); B=sys.argv[1]; os.environ['FORGE_HTML']='http://127.0.0.1:8772/'+B
LANG=sys.argv[2]; HH=sys.argv[3]
from lib import *
AXE=open(os.path.join(QA,'node_modules/axe-core/axe.min.js')).read()
S=json.load(open('lived_store.json'));S['seen']=999;day=S['date']
ms=int(dt.datetime.fromisoformat(day+f'T{HH}:00-05:00').timestamp()*1000)
CLK="(()=>{const R=Date;const off=%d-R.now();class D extends R{constructor(...a){if(a.length)super(...a);else super(R.now()+off);}static now(){return R.now()+off;}}window.Date=D;})()"%ms
ok=[];out=f's85/{LANG}_{HH[:2]}';os.makedirs(out,exist_ok=True)
def chk(n,c,d=''): ok.append(bool(c)); print('PASS' if c else 'FAIL',n,str(d)[:220])
def tabs(pg): return pg.evaluate("[...document.querySelectorAll('.tab')].filter(b=>!b.hidden&&b.offsetParent!==null).map(b=>b.dataset.tab)")
def axe(pg,n):
    if not pg.evaluate("typeof axe!=='undefined'"): pg.add_script_tag(content=AXE)
    v=pg.evaluate("axe.run(document,{runOnly:['wcag2a','wcag2aa']}).then(r=>r.violations.map(v=>v.id+':'+v.nodes.length))");chk('axe: '+n,not v,v)
def fresh(pg,s): setst(pg,s);pg.reload();pg.wait_for_timeout(1300);closemodals(pg)
COUNT=re.compile(r'Next pack|more days? to go|Best:|ベスト|あと\d+日')
with sync_playwright() as p:
    b=p.chromium.launch()
    # a brand-new player
    ctx,pg=newpage(b,390,844,timezone_id='America/New_York',reduced_motion='reduce');pg.add_init_script(CLK);pg.add_init_script(f"localStorage.setItem('forge-lang','{LANG}')")
    pg.goto(P);pg.wait_for_selector('#titleGo');first_card(pg);closemodals(pg);tabto(pg,'today')
    chk('a new player sees Today, Hearth and Binder',tabs(pg)==['today','hearth','binder'],tabs(pg))
    t=pg.inner_text('#view-today');chk('Today counts toward no pack',not COUNT.search(t),COUNT.search(t))
    r=pg.evaluate("(()=>{const b=document.getElementById('btnSet').getBoundingClientRect();return [b.width,b.height]})()");chk('the gear is 44 pt',min(r)>=44,r)
    pg.click('#btnSet');pg.wait_for_timeout(400)
    chk('the gear opens Settings',not pg.evaluate("document.getElementById('view-settings').hidden"))
    chk('on Settings the gear closes it',pg.get_attribute('#btnSet','aria-label') in ('Close settings','設定を閉じる'))
    pg.screenshot(path=f'{out}/new_settings.png');axe(pg,'Settings, new player')
    pg.click('#btnSet');pg.wait_for_timeout(400);chk('closing Settings goes back to Today',not pg.evaluate("document.getElementById('view-today').hidden"))
    chk('the gear has focus again',pg.evaluate("document.activeElement.id")=='btnSet')
    pg.screenshot(path=f'{out}/new_today.png');axe(pg,'Today, new player')
    s=st(pg);s['startDate']=(dt.date.fromisoformat(s['date'])-dt.timedelta(days=3)).isoformat();fresh(pg,s)
    chk('by day 4 the Map and the Book are there',tabs(pg)==['today','hearth','binder','chronicle','book'],tabs(pg))
    ctx.close()
    # a long-time player
    ctx,pg=newpage(b,390,844,timezone_id='America/New_York',device_scale_factor=2,reduced_motion='reduce');pg.add_init_script(CLK)
    pg.goto(P);pg.wait_for_selector('#titleGo');first_card(pg);closemodals(pg);pg.evaluate("l=>localStorage.setItem('forge-lang',l)",LANG)
    s=copy.deepcopy(S);s['packs']=1;s['status']='fresh';fresh(pg,s);tabto(pg,'today')
    chk('five tabs, no Settings tab',tabs(pg)==['today','hearth','binder','chronicle','book'],tabs(pg))
    t=pg.inner_text('#view-today');chk('a waiting pack says it came',('A pack came for you' in t) or ('パックが届きました' in t))
    pg.screenshot(path=f'{out}/today.png')
    fresh(pg,copy.deepcopy(S));tabto(pg,'hearth');pg.wait_for_timeout(400)
    chk('one send chip, no visit chip',pg.locator('#hSend').count()==1 and pg.locator('#hVisit').count()==0)
    pg.click('#hSend');pg.wait_for_timeout(400);ks=pg.evaluate("[...document.querySelectorAll('#modal [data-send]')].map(b=>b.dataset.send)")
    chk('the send sheet offers a visit and a gift',ks[:2]==['visit','gift'],ks)
    chk('its buttons are 44 pt',pg.evaluate("[...document.querySelectorAll('#modal [data-send]')].every(b=>b.getBoundingClientRect().height>=44)"))
    pg.screenshot(path=f'{out}/send.png');axe(pg,'send sheet')
    pg.click('#modal [data-send="visit"]');pg.wait_for_timeout(400);chk('A visit opens the visit sheet',pg.locator('#modal h2').count() and ('visit' in mt(pg) or '遊び' in mt(pg) or 'ところへ' in mt(pg)),mt(pg)[:60]);closemodals(pg)
    pg.click('#hSend');pg.wait_for_timeout(300);pg.click('#modal [data-send="gift"]');pg.wait_for_timeout(400);chk('A gift opens the gift sheet',pg.locator('#giftGo').count()==1);closemodals(pg)
    pg.click('#hPlay');pg.wait_for_timeout(400);t=mt(pg);chk('the games list shows no bests',not COUNT.search(t),COUNT.search(t));closemodals(pg)
    tabto(pg,'settings');pg.wait_for_timeout(300);chk('Settings still opens the old way (tests, links)',not pg.evaluate("document.getElementById('view-settings').hidden"))
    chk('no page errors',not pg._errs,pg._errs[:3]);b.close()
print(f'{sum(ok)}/{len(ok)} passed');sys.exit(0 if all(ok) else 1)
