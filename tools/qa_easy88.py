# 0.88: an easy Forge (Ready / Next up / All pieces, embers only), the month mirror without a count, one "Add to today's page".
#   Run from a folder holding lived_store.json, dev root served at http://127.0.0.1:8772/ : python3 qa_easy88.py app.html en|ja HH:MM
import sys,os,json,datetime as dt,copy,re
QA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','qa'); sys.path.insert(0,QA); B=sys.argv[1]; os.environ['FORGE_HTML']='http://127.0.0.1:8772/'+B
LANG=sys.argv[2]; HH=sys.argv[3]
from lib import *
AXE=open(os.path.join(QA,'node_modules/axe-core/axe.min.js')).read()
S=json.load(open('lived_store.json'));S['seen']=999;day=S['date']
ms=int(dt.datetime.fromisoformat(day+f'T{HH}:00-05:00').timestamp()*1000)
CLK="(()=>{const R=Date;const off=%d-R.now();class D extends R{constructor(...a){if(a.length)super(...a);else super(R.now()+off);}static now(){return R.now()+off;}}window.Date=D;})()"%ms
ok=[];out=f's88/{LANG}_{HH[:2]}';os.makedirs(out,exist_ok=True)
def chk(n,c,d=''): ok.append(bool(c)); print('PASS' if c else 'FAIL',n,str(d)[:220])
def axe(pg,n):
    if not pg.evaluate("typeof axe!=='undefined'"): pg.add_script_tag(content=AXE)
    v=pg.evaluate("axe.run(document,{runOnly:['wcag2a','wcag2aa']}).then(r=>r.violations.map(v=>v.id+':'+v.nodes.length))");chk('axe: '+n,not v,v)
def fresh(pg,s): setst(pg,s);pg.reload();pg.wait_for_timeout(1300);closemodals(pg)
with sync_playwright() as p:
    b=p.chromium.launch();ctx,pg=newpage(b,390,844,timezone_id='America/New_York',device_scale_factor=2,reduced_motion='reduce');pg.add_init_script(CLK)
    pg.goto(P);pg.wait_for_selector('#titleGo');first_card(pg);closemodals(pg);pg.evaluate("l=>localStorage.setItem('forge-lang',l)",LANG)
    s=copy.deepcopy(S);s['forge']={'spent':0,'made':[],'log':{},'bell':'','comp':'','compTo':-1};fresh(pg,s);tabto(pg,'hearth')
    pg.click('#hForge');pg.wait_for_timeout(500)
    h3=pg.evaluate("[...document.querySelectorAll('#modal > * h3.fgh3, #modal h3.fgh3')].filter(h=>!h.closest('details')).map(h=>h.textContent)")
    chk('the Forge opens on Ready to make and Next up',len(h3)>=1 and len(h3)<=2,h3)
    chk('everything else is folded under All pieces',pg.evaluate("!document.querySelector('#modal details.fgall').open")==True)
    sh=pg.evaluate("document.querySelector('#modal .sheet,#modal > div')?.scrollHeight||document.getElementById('modal').scrollHeight");chk('the sheet is short (under two screens)',sh<1700,sh)
    t=mt(pg);chk('no word of spares',not re.search(r'spare|予備',t),t[:120])
    pg.screenshot(path=f'{out}/forge.png');axe(pg,'Forge')
    before=st(pg)['curios'];pid=pg.evaluate("document.querySelector('#modal [data-fmake]')?.dataset.fmake")
    pg.locator('#modal [data-fmake]').first.click();pg.wait_for_timeout(700);after=st(pg)
    chk('making a piece spends embers and no curios',pid in after['forge']['made'] and after['forge']['spent']>0 and all(after['curios'][k]['n']==before[k]['n'] for k in before),pid)
    closemodals(pg)
    # mirror line: a second Clarity day this month says so without a number
    s=copy.deepcopy(S);v=s['todayV'];fresh(pg,s);tabto(pg,'today');t=pg.inner_text('#view-today')
    chk('the month mirror never counts',not re.search(r'\d+ times this month|これで\d+回め',t),re.search(r'.{0,40}this month.{0,40}|今月.{0,30}',t))
    # one Add to today's page
    s=copy.deepcopy(S);s['posts'].pop(day,None);s['journal'].pop(day,None);fresh(pg,s);tabto(pg,'today')
    chk('with no photo or words, one "Add to today\'s page"',pg.locator('#btnAddPage').count()==1 and pg.evaluate("[...document.querySelectorAll('#pcAdd,#btnMargin')].every(b=>b.offsetParent===null)"))
    pg.click('#btnAddPage');pg.wait_for_timeout(400);ks=pg.evaluate("[...document.querySelectorAll('#modal [data-ep]')].map(b=>b.dataset.ep)");chk('it offers a photo and your own words',ks==['pcAdd','btnMargin'],ks)
    pg.screenshot(path=f'{out}/add.png');axe(pg,'Add sheet')
    pg.click('#modal [data-ep="btnMargin"]');pg.wait_for_timeout(500);chk('your own words opens the journal line',pg.locator('#modal #jIn').count()==1);closemodals(pg)
    chk('no page errors',not pg._errs,pg._errs[:3]);b.close()
print(f'{sum(ok)}/{len(ok)} passed');sys.exit(0 if all(ok) else 1)
