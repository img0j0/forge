# 0.89: sheets close with a swipe down, the tab bar tucks away on scroll, a compact title, find a day, Not today.
#   Run from a folder holding lived_store.json, dev root served at http://127.0.0.1:8772/ : python3 qa_iphone89.py app.html en|ja HH:MM
import sys,os,json,datetime as dt,copy,re
QA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','qa'); sys.path.insert(0,QA); B=sys.argv[1]; os.environ['FORGE_HTML']='http://127.0.0.1:8772/'+B
LANG=sys.argv[2]; HH=sys.argv[3]
from lib import *
AXE=open(os.path.join(QA,'node_modules/axe-core/axe.min.js')).read()
S=json.load(open('lived_store.json'));S['seen']=999;day=S['date']
ms=int(dt.datetime.fromisoformat(day+f'T{HH}:00-05:00').timestamp()*1000)
CLK="(()=>{const R=Date;const off=%d-R.now();class D extends R{constructor(...a){if(a.length)super(...a);else super(R.now()+off);}static now(){return R.now()+off;}}window.Date=D;})()"%ms
ok=[];out=f's89/{LANG}_{HH[:2]}';os.makedirs(out,exist_ok=True)
def chk(n,c,d=''): ok.append(bool(c)); print('PASS' if c else 'FAIL',n,str(d)[:220])
def axe(pg,n):
    if not pg.evaluate("typeof axe!=='undefined'"): pg.add_script_tag(content=AXE)
    v=pg.evaluate("axe.run(document,{runOnly:['wcag2a','wcag2aa']}).then(r=>r.violations.map(v=>v.id+':'+v.nodes.length))");chk('axe: '+n,not v,v)
def fresh(pg,s): setst(pg,s);pg.reload();pg.wait_for_timeout(1300);closemodals(pg)
SWIPE="""(dy)=>new Promise(res=>{const sh=document.querySelector('#modal .sheet'),r=sh.getBoundingClientRect(),x=r.left+r.width/2,y0=r.top+30;
  const T=(y)=>new Touch({identifier:1,target:sh,clientX:x,clientY:y});const ev=(t,y)=>sh.dispatchEvent(new TouchEvent(t,{bubbles:true,cancelable:true,touches:t==='touchend'?[]:[T(y)],changedTouches:[T(y)]}));
  ev('touchstart',y0);let i=0;const step=()=>{i++;ev('touchmove',y0+dy*i/8);if(i<8)setTimeout(step,16);else{ev('touchend',y0+dy);setTimeout(res,400);}};setTimeout(step,16);})"""
def scroll(pg,y): pg.evaluate("y=>window.scrollTo(0,y)",y);pg.wait_for_timeout(120);pg.evaluate("y=>window.scrollTo(0,y+1)",y);pg.wait_for_timeout(250)
with sync_playwright() as p:
    b=p.chromium.launch();ctx,pg=newpage(b,390,844,timezone_id='America/New_York',device_scale_factor=2,reduced_motion='reduce');pg.add_init_script(CLK)
    pg.goto(P);pg.wait_for_selector('#titleGo');first_card(pg);closemodals(pg);pg.evaluate("l=>localStorage.setItem('forge-lang',l)",LANG)
    fresh(pg,copy.deepcopy(S));tabto(pg,'hearth');pg.click('#hForge');pg.wait_for_timeout(400)
    chk('a sheet has a grab handle',pg.locator('#modal .sheet > .grab').count()==1)
    pg.evaluate(SWIPE,40);chk('a small pull springs back',not pg.evaluate("document.getElementById('modal').hidden"))
    pg.evaluate(SWIPE,220);chk('a swipe down closes it',pg.evaluate("document.getElementById('modal').hidden"))
    # the tab bar and the compact title
    tabto(pg,'today');pg.wait_for_timeout(300);scroll(pg,0)
    chk('at the top: tabs shown, no compact title',not pg.evaluate("document.body.classList.contains('tabsaway')") and not pg.evaluate("document.body.classList.contains('minion')"))
    scroll(pg,500);chk('scrolling down tucks the tab bar away',pg.evaluate("document.body.classList.contains('tabsaway')"))
    chk('the compact title shows the page title',pg.evaluate("document.body.classList.contains('minion')") and pg.inner_text('#miniT')==pg.inner_text('#title'),pg.inner_text('#miniT'))
    pg.screenshot(path=f'{out}/scrolled.png')
    scroll(pg,300);chk('scrolling up brings it back',not pg.evaluate("document.body.classList.contains('tabsaway')"))
    pg.click('#miniBar');pg.wait_for_timeout(500);chk('tapping the compact title goes back to the top',pg.evaluate("scrollY")<5)
    # find a day
    pg.evaluate("document.querySelector('.tab[data-tab=\"book\"]').click()");pg.wait_for_timeout(500)
    if not pg.locator('#bkQ').count():
        pg.evaluate("()=>{const b=document.getElementById('bkToc');if(b)b.click()}");pg.wait_for_timeout(400)
    chk('the contents page has Find a day',pg.locator('#bkQ').count()==1)
    pg.fill('#bkQ','maples');pg.wait_for_timeout(300);n=pg.locator('#bkQR [data-bkgo]').count();chk('a word you wrote finds its day',n>=1,n)
    pg.screenshot(path=f'{out}/find.png');axe(pg,'contents with results')
    pg.locator('#bkQR [data-bkgo]').first.click();pg.wait_for_timeout(500);chk('and opens that day',pg.evaluate("st=>1",None)==1 and ('maples' in pg.inner_text('#view-chronicle')))
    pg.evaluate("()=>{const b=document.getElementById('bkToc');if(b)b.click()}");pg.wait_for_timeout(400);pg.fill('#bkQ','zzqx');pg.wait_for_timeout(300)
    chk('no match says so',pg.locator('#bkQR [data-bkgo]').count()==0 and len(pg.inner_text('#bkQR'))>5)
    # Not today
    s=copy.deepcopy(S);s['status']='fresh';s['todayCard']=None;s['revealed']=False;s['todayOwn']=None;s['pocket']=None
    s['choices']={'date':day,'list':[{'v':8,'o':None},{'v':4,'o':None},{'v':2,'o':None}],'chosen':None};s['todayV']=8
    fresh(pg,s);tabto(pg,'today');pg.click('#btnTurnGo');pg.wait_for_selector('[data-chrest]',state='visible')
    r=pg.evaluate("document.querySelector('[data-chrest]').getBoundingClientRect().height");chk('Not today is 44 pt',r>=44,r)
    pg.click('[data-chrest]');pg.wait_for_timeout(600);chk('Not today takes a rest day',st(pg)['status']=='rest' and pg.evaluate("document.getElementById('modal').hidden"))
    chk('no page errors',not pg._errs,pg._errs[:3]);b.close()
print(f'{sum(ok)}/{len(ok)} passed');sys.exit(0 if all(ok) else 1)
