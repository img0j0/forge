# 0.86: "How much do you have today?" sizes the calling; notes sealed for later come back to Today on their day.
#   Run from a folder holding lived_store.json, dev root served at http://127.0.0.1:8772/ : python3 qa_size86.py app.html en|ja HH:MM
import sys,os,json,datetime as dt,copy,re
QA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','qa'); sys.path.insert(0,QA); B=sys.argv[1]; os.environ['FORGE_HTML']='http://127.0.0.1:8772/'+B
LANG=sys.argv[2]; HH=sys.argv[3]
from lib import *
AXE=open(os.path.join(QA,'node_modules/axe-core/axe.min.js')).read()
S=json.load(open('lived_store.json'));S['seen']=999;day=S['date']
ms=int(dt.datetime.fromisoformat(day+f'T{HH}:00-05:00').timestamp()*1000)
CLK="(()=>{const R=Date;const off=%d-R.now();class D extends R{constructor(...a){if(a.length)super(...a);else super(R.now()+off);}static now(){return R.now()+off;}}window.Date=D;})()"%ms
ok=[];out=f's86/{LANG}_{HH[:2]}';os.makedirs(out,exist_ok=True)
def chk(n,c,d=''): ok.append(bool(c)); print('PASS' if c else 'FAIL',n,str(d)[:220])
def axe(pg,n):
    if not pg.evaluate("typeof axe!=='undefined'"): pg.add_script_tag(content=AXE)
    v=pg.evaluate("axe.run(document,{runOnly:['wcag2a','wcag2aa']}).then(r=>r.violations.map(v=>v.id+':'+v.nodes.length))");chk('axe: '+n,not v,v)
def fresh(pg,s): setst(pg,s);pg.reload();pg.wait_for_timeout(1300);closemodals(pg)
def det(pg): return pg.inner_text('#chDet') if pg.locator('#chDet').count() else ''
with sync_playwright() as p:
    b=p.chromium.launch();ctx,pg=newpage(b,390,844,timezone_id='America/New_York',device_scale_factor=2,reduced_motion='reduce');pg.add_init_script(CLK)
    pg.goto(P);pg.wait_for_selector('#titleGo');first_card(pg);closemodals(pg);pg.evaluate("l=>localStorage.setItem('forge-lang',l)",LANG)
    s=copy.deepcopy(S);s['status']='fresh';s['todayCard']=None;s['revealed']=False;s['todayOwn']=None;s['pocket']=None
    s['choices']={'date':day,'list':[{'v':8,'o':None},{'v':4,'o':None},{'v':2,'o':None}],'chosen':None};s['todayV']=8
    fresh(pg,s);tabto(pg,'today');pg.click('#btnTurnGo');pg.wait_for_selector('[data-chup]',state='visible')
    z=pg.evaluate("[...document.querySelectorAll('#modal [data-chz]')].map(b=>[b.dataset.chz,b.getAttribute('aria-pressed'),Math.round(b.getBoundingClientRect().height)])")
    chk('three sizes, Some pressed, 44 pt',[x[0] for x in z]==['little','some','plenty'] and z[1][1]=='true' and all(x[2]>=44 for x in z),z)
    pg.click('[data-chup="0"]');pg.wait_for_timeout(400);some=det(pg)
    pg.click('[data-chz="little"]');pg.wait_for_timeout(300);little=det(pg)
    pg.click('[data-chz="plenty"]');pg.wait_for_timeout(300);plenty=det(pg)
    chk('the card\'s words follow the size',len({some,little,plenty})==3,(little[:60],plenty[:60]))
    chk('A little is short and small',('breaths' in little) or ('呼吸' in little),little[:80])
    pg.screenshot(path=f'{out}/choose.png');axe(pg,'choose sheet')
    pg.click('[data-chz="little"]');pg.wait_for_timeout(200);pg.click('[data-chgo="0"]');pg.wait_for_timeout(1500);closemodals(pg)
    t=pg.inner_text('#view-today');chk('today\'s card keeps the small words',('breaths' in t) or ('呼吸' in t),t[:200].replace('\n',' / '))
    chk('the size is saved for today',st(pg)['choices'].get('size')=='little')
    pg.reload();pg.wait_for_timeout(1300);closemodals(pg);t=pg.inner_text('#view-today');chk('and still after a reload',('breaths' in t) or ('呼吸' in t))
    # notes for later
    fresh(pg,copy.deepcopy(S));pg.evaluate("document.querySelector('.tab[data-tab=\"book\"]').click()");pg.wait_for_timeout(500)
    for _ in range(3):
        if pg.locator('#bkSeal').count(): break
        pg.evaluate("()=>{const b=[...document.querySelectorAll('#view-chronicle button')].find(b=>/Contents|目次/.test(b.textContent));b&&b.click()}");pg.wait_for_timeout(300)
        pg.evaluate("()=>{const b=document.querySelector('#view-chronicle [data-bkgo=\"b\"],#view-chronicle [data-bk=\"b\"]');b&&b.click()}");pg.wait_for_timeout(300)
    if not pg.locator('#bkSeal').count():
        n=pg.evaluate("(()=>{let i=0;while(!document.getElementById('bkSeal')&&i<400){const nx=[...document.querySelectorAll('#view-chronicle button')].find(b=>/^(Next|次へ)/.test(b.textContent.trim())||b.id==='bkNext');if(!nx)break;nx.click();i++;}return i})()")
    chk('the back of the book has Notes for later',pg.locator('#bkSeal').count()==1)
    pg.click('#bkSeal');pg.wait_for_timeout(400);pg.fill('#slIn','Remember the snow on the first walk.');pg.click('[data-slw="30"]');pg.click('#slGo');pg.wait_for_timeout(500)
    sl=st(pg).get('sealed',[]);chk('the note is sealed for a month',len(sl)==1 and sl[0]['o']>day and sl[0]['t'].startswith('Remember'),sl)
    pg.click('#bkSeal');pg.wait_for_timeout(400);t=mt(pg);chk('a sealed note stays hidden',('Opens' in t or '開きます' in t) and 'snow on the first' not in t,t[:200])
    pg.screenshot(path=f'{out}/seal.png');axe(pg,'notes sheet');closemodals(pg)
    s=st(pg);s['sealed'][0]['o']=day;[l.update(read=1) for l in s.get('letters',[])];fresh(pg,s);tabto(pg,'today')
    chk('on its day it comes to Today',pg.locator('#btnSealed').count()==1)
    pg.click('#btnSealed');pg.wait_for_timeout(500);t=mt(pg);chk('and opens with the words',('snow on the first walk' in t),t[:120]);pg.screenshot(path=f'{out}/opened.png');closemodals(pg)
    chk('once read it leaves Today',pg.locator('#btnSealed').count()==0 and st(pg)['sealed'][0].get('r')==day)
    chk('no page errors',not pg._errs,pg._errs[:3]);b.close()
print(f'{sum(ok)}/{len(ok)} passed');sys.exit(0 if all(ok) else 1)
