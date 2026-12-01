# 0.87: moon nights and sitting by the fire (discovery run, items 9 and 11).
#  1. The Hearth's night sky has tonight's real moon, worked out from the date on the phone (no internet): its shape
#     follows the phase, and a full moon is a pixel bigger. Today says "A full moon tonight" on full-moon days.
#  2. Sit by the fire a while: from Close the day ("Sit by the fire a while") or a Hearth chip after 7 pm. The scene
#     fills the screen, the page and tabs step away, and the screen dims slowly. Choose 10 or 20 minutes (the screen
#     stays awake, then the fire goes quiet and Today comes back) or until you leave. Escape or "Leave the fire" ends it.
import re,subprocess,os
S=open(os.environ.get('BASE','base86.html')).read()
def rep(old,new,n=1):
    global S
    c=S.count(old); assert c==n,(c,n,old[:90]); S=S.replace(old,new)
rep("const VERSION='prototype 0.86'","const VERSION='prototype 0.87'")
rep("<title>Forgelings (prototype 0.86)</title>","<title>Forgelings (prototype 0.87)</title>")

MOON=r'''/* 0.87: the real moon. Age in days since a known new moon (2000-01-06 18:14 UTC), at 9 pm on the journal's day. */
const MOON_P=29.530588853,MOON_0=Date.UTC(2000,0,6,18,14);
const moonAge=k=>{const a=((new Date(k+'T21:00:00').getTime()-MOON_0)/864e5)%MOON_P;return a<0?a+MOON_P:a;};
const moonFull=k=>Math.abs(moonAge(k)-MOON_P/2)<1;
function moonPix(put,cx,cy,R,age,col){const k=Math.cos(2*Math.PI*age/MOON_P),wax=age<MOON_P/2;
  for(let y=-R;y<=R;y++){const w=Math.sqrt(Math.max(0,R*R-y*y))+.3;for(let x=-R;x<=R;x++){if(x*x+y*y>R*R+1)continue;if(wax?x>k*w-.5:x<-k*w+.5)put(cx+x,cy+y,col);}}}
const nightNow=()=>{const h=new Date().getHours();return h>=19||h<5;};
'''
rep("function buildHearthBG(mode,style,fs){",MOON+"function buildHearthBG(mode,style,fs){")
rep("for(let i=0;i<46;i++)put(r()*HW,r()*28,style==='gilded'?'#FFD36B':(mode==='night'||style==='snow')?'#FFFFFF':'#F6E8FF');}",
    "for(let i=0;i<46;i++)put(r()*HW,r()*28,style==='gilded'?'#FFD36B':(mode==='night'||style==='snow')?'#FFFFFF':'#F6E8FF');}\n  if(mode==='night'&&style!=='gilded')moonPix(put,HW-18,9,moonFull(state.date)?6:5,moonAge(state.date),'#FFF3C8');")
rep("key=mode+'|'+bdk+'|'+fs.join(',');","key=mode+'|'+bdk+'|'+fs.join(',')+'|'+state.date;")
rep("  {const sd=sealDue()[0];",
    "  if(moonFull(state.date))rows.push(row('btnMoon',sigilSVG(8,'#FFE08A'),'A full moon tonight','Your Forgelings will be out by the fire to watch it rise.','',false));\n  {const sd=sealDue()[0];")
rep("  else if(b.id==='btnSealed'){","  else if(b.id==='btnMoon')document.querySelector('.tab[data-tab=\"hearth\"]').click();\n  else if(b.id==='btnSealed'){")

FS=r'''/* 0.87: sit by the fire a while. Nothing is saved; the Hearth's own fire sound plays if sound is on. */
let fsT=0,fsWake=null,fsDim=0;
function fireside(){
  document.querySelector('.tab[data-tab="hearth"]').click();document.body.classList.add('fside');
  const b=document.createElement('div');b.id='fsBar';b.setAttribute('role','group');b.setAttribute('aria-label','By the fire');
  b.innerHTML=`<p>Sit as long as you like. The fire will keep going.</p><div class="chips">${[[10,'10 minutes'],[20,'20 minutes'],[0,'Until I leave']].map(([m,l])=>`<button class="chip" data-fsm="${m}" aria-pressed="${m===0}">${l}</button>`).join('')}</div><button class="ghost" id="fsEnd">Leave the fire</button>`;
  document.body.appendChild(b);b.addEventListener('click',fsClick);document.addEventListener('keydown',fsKey);fsSet(0);
  fsDim=setTimeout(()=>document.body.classList.add('fsdim'),1500);const e=$('#fsEnd');if(e)e.focus();}
function fsSet(m){clearTimeout(fsT);fsT=0;document.querySelectorAll('[data-fsm]').forEach(x=>x.setAttribute('aria-pressed',String(+x.dataset.fsm===m)));
  if(m)fsT=setTimeout(()=>fsEnd(true),m*60000);
  try{if(fsWake){fsWake.release();fsWake=null;}if(m&&navigator.wakeLock)navigator.wakeLock.request('screen').then(w=>{fsWake=w;}).catch(()=>{});}catch(e){}}
function fsClick(e){const m=e.target.closest('[data-fsm]');if(m){fsSet(+m.dataset.fsm);sfx('select');return;}if(e.target.closest('#fsEnd'))fsEnd(false);}
function fsKey(e){if(e.key==='Escape')fsEnd(false);}
function fsEnd(slept){clearTimeout(fsT);clearTimeout(fsDim);fsT=0;try{if(fsWake)fsWake.release();}catch(e){}fsWake=null;
  document.body.classList.remove('fside','fsdim');const b=$('#fsBar');if(b)b.remove();document.removeEventListener('keydown',fsKey);
  if(slept)document.querySelector('.tab[data-tab="today"]').click();else{const h=document.getElementById('hFireside');if(h)h.focus();}}
'''
rep("function hearthBtn(b){",FS+"function hearthBtn(b){")
rep("<button class=\"chip\" id=\"hChange\">Change who is here</button>","<button class=\"chip\" id=\"hChange\">Change who is here</button>${nightNow()?'<button class=\"chip\" id=\"hFireside\">Sit by the fire a while</button>':''}")
rep("  if(b.id==='hSend'){openSendHub(c);return;}","  if(b.id==='hSend'){openSendHub(c);return;}\n  if(b.id==='hFireside'){fireside();return;}")
rep("<button class=\"primary\" id=\"gnGo\">Goodnight</button></div>`;}","<button class=\"outline\" id=\"gnSit\">Sit by the fire a while</button><button class=\"primary\" id=\"gnGo\">Goodnight</button></div>`;}")
rep("  else if(b.id==='gnGo'){","  else if(b.id==='gnSit'){state.closed=state.date;const gc=companion()||mateNow();if(gc)hf.msg=`${gc.nick||gc.name} is asleep by the fire.`;save();closeModal();renderToday();fireside();}\n  else if(b.id==='gnGo'){")
rep(".hgrid{margin-top:8px}",
    "body.fside{background:#07050d}body.fside .top,body.fside .tabs,body.fside #view-hearth>*:not(.hearthwrap),body.fside .updbar{display:none !important}\n"
    "body.fside #view-hearth .hearthwrap{position:fixed;left:0;right:0;top:max(40px,env(safe-area-inset-top));margin:0 auto;width:100vw;max-width:900px;transform:none !important;z-index:5;padding:0 !important;background:#000 !important;box-shadow:none !important}\n"
    "body.fside::after{content:'';position:fixed;inset:0;background:#000;opacity:0;pointer-events:none;z-index:6;transition:opacity 240s linear}body.fside.fsdim::after{opacity:.55}\n"
    "#fsBar{position:fixed;left:0;right:0;bottom:max(20px,env(safe-area-inset-bottom));z-index:7;display:flex;flex-direction:column;align-items:center;gap:10px;color:#F3E9D2;text-align:center;padding:0 16px}\n"
    "#fsBar p{margin:0;font-size:16px;color:#F3E9D2}#fsBar .chips{display:flex;gap:8px;flex-wrap:wrap;justify-content:center}#fsBar .chip{min-height:44px;background:#211A33 !important;color:#F3E9D2 !important;border:1.5px solid #6B5C8F !important}#fsBar .chip[aria-pressed=\"true\"]{background:#FFD36B !important;color:#2E2A47 !important;border-color:#FFD36B !important}#fsBar .ghost{color:#F3E9D2 !important;min-height:44px}\n"
    "@media (prefers-reduced-motion:reduce){body.fside::after{transition:none}}\n.hgrid{margin-top:8px}")

out=os.environ.get('OUT','work.html'); open(out,'w').write(S)
js=re.findall(r'<script>([\s\S]*?)</script>',S); open('/tmp/chk87.js','w').write('\n;\n'.join(js))
r=subprocess.run(['node','--check','/tmp/chk87.js'],capture_output=True,text=True); print('node --check',r.returncode,r.stderr[:600],'->',out)
