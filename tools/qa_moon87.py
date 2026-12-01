# 0.87: tonight's real moon over the Hearth, a full-moon line on Today, and sitting by the fire a while.
#   Run from a folder holding lived_store.json, dev root served at http://127.0.0.1:8772/ : python3 qa_moon87.py app.html en|ja
import sys,os,json,datetime as dt,copy,re
QA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','qa'); sys.path.insert(0,QA); B=sys.argv[1]; os.environ['FORGE_HTML']='http://127.0.0.1:8772/'+B
LANG=sys.argv[2]
from lib import *
AXE=open(os.path.join(QA,'node_modules/axe-core/axe.min.js')).read()
S=json.load(open('lived_store.json'));S['seen']=999
ok=[];out=f's87/{LANG}';os.makedirs(out,exist_ok=True)
def chk(n,c,d=''): ok.append(bool(c)); print('PASS' if c else 'FAIL',n,str(d)[:220])
def axe(pg,n):
    if not pg.evaluate("typeof axe!=='undefined'"): pg.add_script_tag(content=AXE)
    v=pg.evaluate("axe.run(document,{runOnly:['wcag2a','wcag2aa']}).then(r=>r.violations.map(v=>v.id+':'+v.nodes.length))");chk('axe: '+n,not v,v)
MOONPX="(()=>{const c=document.getElementById('hearthCv');if(!c)return -1;const d=c.getContext('2d').getImageData(88,1,24,20).data;let n=0;for(let i=0;i<d.length;i+=4)if(d[i]>=150&&d[i+1]>=140&&d[i+2]>=110&&d[i]-d[i+2]>=25)n++;return n})()"
def session(b,day,hh,extra=lambda s:None):
    ms=int(dt.datetime.fromisoformat(day+f'T{hh}:00-05:00').timestamp()*1000)
    clk="(()=>{const R=Date;const off=%d-R.now();class D extends R{constructor(...a){if(a.length)super(...a);else super(R.now()+off);}static now(){return R.now()+off;}}window.Date=D;})()"%ms
    ctx,pg=newpage(b,390,844,timezone_id='America/New_York',device_scale_factor=2,reduced_motion='reduce');pg.add_init_script(clk)
    pg.goto(P);pg.wait_for_selector('#titleGo');first_card(pg);closemodals(pg);pg.evaluate("l=>localStorage.setItem('forge-lang',l)",LANG)
    s=copy.deepcopy(S);s['date']=day;[l.update(read=1) for l in s.get('letters',[])];extra(s);setst(pg,s);pg.reload();pg.wait_for_timeout(1400);closemodals(pg);return ctx,pg
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx,pg=session(b,'2026-12-15','21:00');tabto(pg,'today')
    chk('no full-moon line on an ordinary night',pg.locator('#btnMoon').count()==0)
    tabto(pg,'hearth');pg.wait_for_timeout(600);cres=pg.evaluate(MOONPX);chk('a crescent-to-half moon over the Hearth tonight',8<cres<60,cres)
    chk('no fire chip before the day is closed',pg.locator('#hFireside').count()==0)
    tabto(pg,'today');pg.wait_for_timeout(300)
    if pg.locator('#btnClose').count():
        pg.click('#btnClose');pg.wait_for_timeout(500);chk('Close the day offers the fire',pg.locator('#gnSit').count()==1)
        pg.click('#gnSit');pg.wait_for_timeout(600);chk('and sits by it, closing the day',pg.evaluate("document.body.classList.contains('fside')") and st(pg).get('closed')=='2026-12-15')
    else: chk('Close the day is on Today tonight',False)
    chk('sitting by the fire hides the page and tabs',pg.evaluate("document.body.classList.contains('fside')&&getComputedStyle(document.querySelector('.tabs')).display==='none'&&getComputedStyle(document.querySelector('.top')).display==='none'"))
    w=pg.evaluate("document.querySelector('.hearthwrap').getBoundingClientRect().width");chk('the fire fills the width',w>=385,w)
    bs=pg.evaluate("[...document.querySelectorAll('#fsBar button')].map(b=>Math.round(b.getBoundingClientRect().height))");chk('four controls, all 44 pt',len(bs)==4 and min(bs)>=44,bs)
    pg.click('[data-fsm="20"]');chk('a timer can be chosen',pg.get_attribute('[data-fsm="20"]','aria-pressed')=='true' and pg.get_attribute('[data-fsm="0"]','aria-pressed')=='false')
    pg.screenshot(path=f'{out}/fireside.png');axe(pg,'by the fire')
    pg.click('#fsEnd');pg.wait_for_timeout(300);chk('Leave the fire brings the Hearth back',not pg.evaluate("document.body.classList.contains('fside')") and pg.locator('#fsBar').count()==0)
    chk('once the day is closed, the Hearth has the fire chip',pg.locator('#hFireside').count()==1)
    pg.click('#hFireside');pg.wait_for_timeout(300);pg.keyboard.press('Escape');pg.wait_for_timeout(300);chk('Escape ends it, focus back on the chip',not pg.evaluate("document.body.classList.contains('fside')") and pg.evaluate("document.activeElement.id")=='hFireside')
    chk('no page errors',not pg._errs,pg._errs[:3]);ctx.close()
    ctx,pg=session(b,'2026-12-24','21:00',lambda s:s['hearth'].update(sleep=None));tabto(pg,'today')
    chk('a full moon tonight on Today',pg.locator('#btnMoon').count()==1);pg.screenshot(path=f'{out}/today_full.png');axe(pg,'Today on a full moon')
    pg.click('#btnMoon');pg.wait_for_timeout(700);full=pg.evaluate(MOONPX);chk('it opens the Hearth, where the moon is full',not pg.evaluate("document.getElementById('view-hearth').hidden") and full>=90,full)
    pg.screenshot(path=f'{out}/hearth_full.png');chk('no page errors',not pg._errs,pg._errs[:3]);ctx.close()
    ctx,pg=session(b,'2026-12-24','12:00');tabto(pg,'hearth');pg.wait_for_timeout(500)
    chk('no fire chip by day',pg.locator('#hFireside').count()==0);ctx.close();b.close()
print(f'{sum(ok)}/{len(ok)} passed');sys.exit(0 if all(ok) else 1)
