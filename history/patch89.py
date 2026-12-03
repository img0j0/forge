# 0.89 "Feels like iPhone" (Hunter, December 3: "Let's do it" to five UI ideas from today's best apps).
#  1. Sheets have a grab handle and close with a swipe down (when the sheet is scrolled to its top and may be dismissed).
#  2. The tab bar tucks away while you scroll down a long page and comes back when you scroll up, reach the end,
#     change tab or move keyboard focus into it.
#  3. Once the page title scrolls away, a compact title bar shows it at the top; tapping it scrolls back up.
#  4. Find a day: the book's contents page searches your own words and each day's page.
#  5. "Not today" beside A little / Some / Plenty takes a rest day straight from the choose sheet.
import re,subprocess,os
S=open(os.environ.get('BASE','base881.html')).read()
def rep(old,new,n=1):
    global S
    c=S.count(old); assert c==n,(c,n,old[:90]); S=S.replace(old,new)
rep("const VERSION='prototype 0.88.1'","const VERSION='prototype 0.89'")
rep("<title>Forgelings (prototype 0.88.1)</title>","<title>Forgelings (prototype 0.89)</title>")

# 1. swipe-down sheets
rep('modal.innerHTML=`<div class="scrim" data-dismiss="${dismiss!==false}"><div class="sheet" role="dialog" aria-modal="true">${html}</div></div>`;',
    'modal.innerHTML=`<div class="scrim" data-dismiss="${dismiss!==false}"><div class="sheet" role="dialog" aria-modal="true">${dismiss!==false?\'<div class="grab" aria-hidden="true"></div>\':\'\'}${html}</div></div>`;')
SWIPE=r'''/* 0.89: swipe a sheet down to close it, as on iPhone. Only from the sheet's top, only when it may be dismissed. */
(()=>{let sw=null;
  modal.addEventListener('touchstart',e=>{const sh=e.target.closest('.sheet'),sc=e.target.closest('.scrim');if(!sh||!sc||sc.dataset.dismiss!=='true'||sh.scrollTop>0||e.touches.length>1)return;
    if(e.target.closest('input,textarea,select,canvas,.pg'))return;sw={sh,y:e.touches[0].clientY,x:e.touches[0].clientX,dy:0,t:Date.now(),on:false};},{passive:true});
  modal.addEventListener('touchmove',e=>{if(!sw)return;const dy=e.touches[0].clientY-sw.y,dx=e.touches[0].clientX-sw.x;
    if(!sw.on){if(dy>8&&dy>Math.abs(dx)*1.3&&sw.sh.scrollTop<=0){sw.on=true;sw.sh.style.transition='none';}else if(dy<-4||Math.abs(dx)>12){sw=null;return;}else return;}
    sw.dy=Math.max(0,dy);sw.sh.style.transform=`translateY(${sw.dy}px)`;if(e.cancelable)e.preventDefault();},{passive:false});
  const end=()=>{if(!sw)return;const s=sw;sw=null;if(!s.on)return;const v=s.dy/Math.max(1,Date.now()-s.t);
    s.sh.style.transition='transform .2s ease';if(s.dy>110||(s.dy>40&&v>.6)){s.sh.style.transform='translateY(110%)';setTimeout(closeModal,REDUCE?0:180);}else s.sh.style.transform='';};
  modal.addEventListener('touchend',end);modal.addEventListener('touchcancel',end);})();
'''
rep("function openOverlay(html,dismiss){",SWIPE+"function openOverlay(html,dismiss){")

# 2 + 3. tab bar tucks away; compact title
rep('<header class="top">','<div class="minibar" id="miniBar" aria-hidden="true"><span id="miniT"></span></div><header class="top">')
SCROLL=r'''/* 0.89: the tab bar tucks away while you scroll down and returns on the way up; a compact title once the big one has gone. */
(()=>{let lastY=scrollY,tick=false;
  const upd=()=>{tick=false;const y=scrollY,d=y-lastY,end=innerHeight+y>=document.documentElement.scrollHeight-8,open=!modal.hidden||document.body.classList.contains('fside');
    if(Math.abs(d)>=6||end||y<60){document.body.classList.toggle('tabsaway',!open&&!end&&y>=60&&d>0);lastY=y;}
    const h=$('#title'),b=h?h.getBoundingClientRect().bottom:1,on=!open&&b<0;if(on&&h)$('#miniT').textContent=h.textContent;document.body.classList.toggle('minion',on);};
  addEventListener('scroll',()=>{if(!tick){tick=true;requestAnimationFrame(upd);}},{passive:true});
  $('#miniBar').addEventListener('click',()=>scrollTo({top:0,behavior:REDUCE?'auto':'smooth'}));
  document.querySelector('.tabs').addEventListener('focusin',()=>document.body.classList.remove('tabsaway'));})();
'''
rep("$('#btnSet').addEventListener('click',",SCROLL+"$('#btnSet').addEventListener('click',")
rep("  const bs=$('#btnSet');","  document.body.classList.remove('tabsaway','minion');\n  const bs=$('#btnSet');")

# 4. find a day
FIND=r'''/* 0.89: find a day by a word: your own words and each day's page, newest first. */
function bkFind(q){q=(q||'').trim().toLowerCase();const R=$('#bkQR');if(!R)return;if(q.length<2){R.innerHTML='';return;}
  const hits=[...entryDays()].sort().reverse().map(k=>{const e=state.journal&&state.journal[k],j=e&&e.text?e.text:'',w=entryLine(k)||'',t=j+' · '+w,i=t.toLowerCase().indexOf(q);return i<0?null:[k,t,i];}).filter(Boolean).slice(0,8);
  R.innerHTML=hits.length?hits.map(([k,t,i])=>{let a=Math.max(0,i-28);if(a){const sp=t.indexOf(' ',a);if(sp>=0&&sp<i)a=sp+1;}const s=(a?'…':'')+t.slice(a,i+q.length+40)+(i+q.length+40<t.length?'…':'');
    return `<button class="btrow" data-bkgo="d:${k}"><span><b>${dateLabel(k)}</b><span class="muted small">${esc(s)}</span></span></button>`;}).join(''):'<p class="muted small">No page has that word yet.</p>';}
document.addEventListener('input',e=>{if(e.target&&e.target.id==='bkQ')bkFind(e.target.value);});
'''
rep("function bkToc(){",FIND+"function bkToc(){")
rep('return `<div class="zpage btoc"><p class="zk">Contents</p>${M.map(',
    'return `<div class="zpage btoc"><p class="zk">Contents</p><div class="bkfind"><label class="field"><span>Find a day</span><input id="bkQ" type="search" autocomplete="off" placeholder="A word you wrote"></label><div id="bkQR" aria-live="polite"></div></div>${M.map(')

# 5. Not today
rep("${[['little','A little'],['some','Some'],['plenty','Plenty']].map(([k,l])=>`<button class=\"chip\" data-chz=\"${k}\" aria-pressed=\"${daySize()===k}\">${l}</button>`).join('')}</div></div>",
    "${[['little','A little'],['some','Some'],['plenty','Plenty']].map(([k,l])=>`<button class=\"chip\" data-chz=\"${k}\" aria-pressed=\"${daySize()===k}\">${l}</button>`).join('')}</div><button class=\"ghost chrest\" data-chrest>Not today: take a rest day</button></div>")
rep("modal.addEventListener('click',e=>{const z=e.target.closest('[data-chz]');",
    "modal.addEventListener('click',e=>{if(!e.target.closest('[data-chrest]'))return;closeModal();restToday();});\nmodal.addEventListener('click',e=>{const z=e.target.closest('[data-chz]');")

rep(".hgrid{margin-top:8px}",
    ".grab{width:40px;height:5px;border-radius:3px;background:currentColor;opacity:.25;margin:-10px auto 12px}html.jr .grab{border-radius:0}\n"
    ".tabs{transition:transform .25s ease}body.tabsaway .tabs{transform:translateY(calc(100% + 24px))}\n"
    ".minibar{position:fixed;top:0;left:0;right:0;z-index:19;display:flex;justify-content:center;align-items:flex-end;padding:calc(6px + env(safe-area-inset-top,0px)) 56px 8px;background:var(--surface);border-bottom:1.5px solid var(--line);font-weight:700;font-size:16px;transform:translateY(-110%);transition:transform .2s ease;cursor:pointer}\n"
    "html.jr .minibar{background:var(--jpaper);color:var(--ink);border:0;box-shadow:0 3px 0 var(--jedge);font:700 22px/1.2 var(--hand,cursive)}body.minion .minibar{transform:none}body.fside .minibar{display:none}\n"
    "@media (prefers-reduced-motion:reduce){.tabs,.minibar{transition:none}}\n"
    ".jbook .bkfind .field span{color:#5E5470}.jbook .bkfind input,html .app .jbook #bkQ{background:#FFFDF6 !important;color:#2E2A47 !important;border:2px solid #2E2A47 !important;box-shadow:none !important}.jbook .bkfind input::placeholder{color:#6E6580}.jbook .bkfind input:focus,.jbook .bkfind input:focus-visible,html .app .jbook #bkQ:focus{box-shadow:none !important;background:#FFFDF6 !important;color:#2E2A47 !important;outline:3px solid #B07A12 !important;outline-offset:1px}\n.bkfind{margin:6px 0 14px}.bkfind .field{margin:0}.bkfind input{width:100%;min-height:44px;font-size:16px}#bkQR .btrow{margin-top:6px}\n"
    ".chrest{display:block;margin:8px auto 0;min-height:44px}\n.hgrid{margin-top:8px}")

out=os.environ.get('OUT','work.html'); open(out,'w').write(S)
js=re.findall(r'<script>([\s\S]*?)</script>',S); open('/tmp/chk89.js','w').write('\n;\n'.join(js))
r=subprocess.run(['node','--check','/tmp/chk89.js'],capture_output=True,text=True); print('node --check',r.returncode,r.stderr[:600],'->',out)
