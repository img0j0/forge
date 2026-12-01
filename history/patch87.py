# 0.87: moon nights and sitting by the fire (discovery run, items 9 and 11).
#  1. The Hearth's night moon (it was always a full disk) is now tonight's real moon, worked out from the date on the phone (no internet): its shape
#     follows the phase, and a full moon is a pixel bigger. Today says "A full moon tonight" on full-moon days.
#  2. Sit by the fire a while: from Close the day ("Sit by the fire a while") or, once the day is closed, a Hearth chip after 7 pm (only then, to keep the Hearth within qa_43's length). The scene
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
rep("  if(style!=='cave')for(let y=-6;y<=6;y++)for(let x=-6;x<=6;x++)if(x*x+y*y<=(dayish?20:30))put(mx+x,my+y,style==='gilded'?'#FFD36B':dayish?'#FFEFA0':'#FFF4C9');",
    "  if(!style&&mode==='night')moonPix(put,mx,my,moonFull(state.date)?6:5,moonAge(state.date),'#FFF4C9');\n  else if(style!=='cave')for(let y=-6;y<=6;y++)for(let x=-6;x<=6;x++)if(x*x+y*y<=(dayish?20:30))put(mx+x,my+y,style==='gilded'?'#FFD36B':dayish?'#FFEFA0':'#FFF4C9');")
rep("key=mode+'|'+bdk+'|'+fs.join(',');","key=mode+'|'+bdk+'|'+fs.join(',')+'|'+state.date;")
rep("  {const sd=sealDue()[0];",
    "  if(moonFull(state.date))rows.push(row('btnMoon',sigilSVG(8,'#FFE08A'),'A full moon tonight','Your Forgelings will be out by the fire to watch it rise.','',false));\n  {const sd=sealDue()[0];")
rep("  else if(b.id==='btnSealed'){","  else if(b.id==='btnMoon')document.querySelector('.tab[data-tab=\"hearth\"]').click();\n  else if(b.id==='btnSealed'){")

FS=r'''/* 0.87: sit by the fire a while. Nothing is saved; the Hearth's own fire sound plays if sound is on. */
let fsT=0,fsWake=null,fsDim=0;
function fireside(){
  document.querySelector('.tab[data-tab="hearth"]').click();document.body.classList.add('fside');
  const b=document.createElement('div');b.id='fsBar';
  b.innerHTML=`<p>Sit as long as you like. The fire will keep going.</p><div class="chips">${[[10,'Ten minutes'],[20,'Twenty minutes'],[0,'Until I leave']].map(([m,l])=>`<button class="chip" data-fsm="${m}" aria-pressed="${m===0}">${l}</button>`).join('')}</div><button class="ghost" id="fsEnd">Leave the fire</button>`;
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
rep("<button class=\"chip\" id=\"hChange\">Change who is here</button>","<button class=\"chip\" id=\"hChange\">Change who is here</button>${nightNow()&&state.closed===state.date?'<button class=\"chip\" id=\"hFireside\">Sit by the fire a while</button>':''}")
rep("  if(b.id==='hSend'){openSendHub(c);return;}","  if(b.id==='hSend'){openSendHub(c);return;}\n  if(b.id==='hFireside'){fireside();return;}")
rep("<button class=\"primary\" id=\"gnGo\">Goodnight</button></div>`;}","<button class=\"outline\" id=\"gnSit\">Sit by the fire a while</button><button class=\"primary\" id=\"gnGo\">Goodnight</button></div>`;}")
rep("  else if(b.id==='gnGo'){","  else if(b.id==='gnSit'){state.closed=state.date;const gc=companion()||mateNow();if(gc)hf.msg=`${gc.nick||gc.name} is asleep by the fire.`;save();closeModal();renderToday();fireside();}\n  else if(b.id==='gnGo'){")
rep(".hgrid{margin-top:8px}",
    "body.fside{background:#07050d}body.fside .top,body.fside .tabs,body.fside #view-hearth>*:not(.hearthwrap),body.fside .updbar{display:none !important}\n"
    "body.fside #view-hearth .hearthwrap::before,body.fside #view-hearth .hearthwrap::after{display:none !important}body.fside #view-hearth .hearthwrap{position:fixed;left:0;right:0;top:max(40px,calc(42vh - min(28vw,252px)));margin:0 auto;width:100vw;max-width:900px;transform:none !important;z-index:5;padding:0 !important;background:#000 !important;box-shadow:none !important}\n"
    "body.fside::before{content:'';position:fixed;inset:0;background:#07050d;z-index:4}body.fside::after{content:'';position:fixed;inset:0;background:#000;opacity:0;pointer-events:none;z-index:6;transition:opacity 240s linear}body.fside.fsdim::after{opacity:.55}\n"
    "#fsBar{position:fixed;left:0;right:0;bottom:max(20px,env(safe-area-inset-bottom));z-index:7;display:flex;flex-direction:column;align-items:center;gap:10px;color:#F3E9D2;text-align:center;padding:0 16px}\n"
    "#fsBar p{margin:0;font-size:16px;color:#F3E9D2}#fsBar .chips{display:flex;gap:8px;flex-wrap:wrap;justify-content:center}#fsBar .chip{min-height:44px;background:#211A33 !important;color:#F3E9D2 !important;border:1.5px solid #6B5C8F !important}#fsBar .chip[aria-pressed=\"true\"]{background:#FFD36B !important;color:#2E2A47 !important;border-color:#FFD36B !important}#fsBar .ghost{color:#F3E9D2 !important;min-height:44px}\n"
    "@media (prefers-reduced-motion:reduce){body.fside::after{transition:none}}\n.hgrid{margin-top:8px}")

out=os.environ.get('OUT','work.html'); open(out,'w').write(S)
js=re.findall(r'<script>([\s\S]*?)</script>',S); open('/tmp/chk87.js','w').write('\n;\n'.join(js))
r=subprocess.run(['node','--check','/tmp/chk87.js'],capture_output=True,text=True); print('node --check',r.returncode,r.stderr[:600],'->',out)

# What's New: three new notes on top, six kept (SEEN_V 57). The same edit is applied to the Japanese entry.
NEW_EN=['<li><b>A card that fits your day.</b> When you choose today’s card, say how much you have: a little, some or plenty. Its small thing changes size to match.</li>',
 '<li><b>Notes for later.</b> At the back of your book, write to yourself and seal it for a month, or a year. On its day it comes back to Today.</li>',
 '<li><b>By the fire at night.</b> The moon over your Hearth is tonight’s real moon. After Close the day, sit by the fire a while; it can go quiet on its own. Settings is now the small gear at the top of each page.</li>']
def wn(s,new):
    i=s.index('<ul class="newlist">')+len('<ul class="newlist">');j=s.index('</ul>',i)
    items=re.findall(r'<li>.*?</li>',s[i:j],re.S);assert len(items)==6,len(items)
    return s[:i]+''.join(new+items[:3])+'\n    '+s[j:]
S=open(out).read();S=wn(S,NEW_EN);S=S.replace('const SEEN_V=56;','const SEEN_V=57;');assert 'const SEEN_V=57;' in S;open(out,'w').write(S)
print('whats new updated')
