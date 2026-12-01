# 0.85 "Simpler" (Hunter, November 30: "Love it. Please implement how you see fit" to the discovery run).
#  1. No pack countdown: packs still come every fifth day, but Today never counts toward one. "A pack came for you."
#  2. Settings leaves the tab bar: a gear at the top right of every page (#btnSet); on Settings it closes back.
#  3. One "Send something to a friend" sheet on the Hearth (a visit, a gift, a statue link).
#  4. The games list shows no bests or pressed counts; the result page still says a new best.
#  5. Tabs appear when they matter: the Map once a Forgeling has brought something home (or day 4), the Book from
#     the second page (or day 4). A toast says so the first time it opens in a session where it was hidden.
import re,subprocess,os
S=open(os.environ.get('BASE','base84.html')).read()
def rep(old,new,n=1):
    global S
    c=S.count(old); assert c==n,(c,n,old[:90]); S=S.replace(old,new)
rep("const VERSION='prototype 0.84'","const VERSION='prototype 0.85'")
rep("<title>Forgelings (prototype 0.84)</title>","<title>Forgelings (prototype 0.85)</title>")

# 1. packs
rep("rows.push(row('btnPack',IC.pack,'A pack is ready','Five new Forgelings, earned by showing up.','',true));",
    "rows.push(row('btnPack',IC.pack,'A pack came for you','Five new Forgelings, earned by showing up.','',true));")
i=S.index("  else if(state.packs===0)rows.push(row('',IC.pack,'Next pack',");j=S.index('\n',i)
S=S[:i]+S[j+1:]
rep("<p class=\"rv-title\" style=\"color:#FFD36B\">That was your fifth day. A pack is ready!</p>","<p class=\"rv-title\" style=\"color:#FFD36B\">A pack came for you!</p>")
rep("else if(gained)toast('A pack is ready to open.');","else if(gained)toast('A pack came for you.');")

# 2. Settings from the top corner
GEAR='<svg class="pi" viewBox="0 0 12 12" aria-hidden="true"><path fill="currentColor" d="M5 0h2v2h-2zM5 10h2v2h-2zM0 5h2v2h-2zM10 5h2v2h-2zM3 2h6v1h-6zM3 9h6v1h-6zM2 3h1v6h-1zM9 3h1v6h-1zM5 5h2v2h-2z"/></svg>'
SHUT='<svg class="pi" viewBox="0 0 12 12" aria-hidden="true"><path fill="currentColor" d="M2 2h2v1h-2zM8 2h2v1h-2zM3 3h2v1h-2zM7 3h2v1h-2zM4 4h4v1h-4zM5 5h2v2h-2zM4 7h4v1h-4zM3 8h2v1h-2zM7 8h2v1h-2zM2 9h2v1h-2zM8 9h2v1h-2z"/></svg>'
rep('<header class="top"><h1 id="title">Today</h1>','<header class="top"><button class="topset" id="btnSet" type="button" aria-label="Settings">'+GEAR+'</button><h1 id="title">Today</h1>')
rep("  document.querySelector('.tab[data-tab=\"chronicle\"]').hidden=!lore;\n  if(!lore&&tab==='chronicle')tab='today';",
    "  const mapOn=lore&&tabOpen('map'),bookOn=tabOpen('book');\n  document.querySelector('.tab[data-tab=\"chronicle\"]').hidden=!mapOn;document.querySelector('.tab[data-tab=\"book\"]').hidden=!bookOn;\n  document.querySelector('.tab[data-tab=\"settings\"]').hidden=true;\n  if(!lore&&tab==='chronicle')tab='today';\n  const bs=$('#btnSet');bs.innerHTML=tab==='settings'?"+repr(SHUT)+":"+repr(GEAR)+";bs.setAttribute('aria-label',tab==='settings'?'Close settings':'Settings');")
TABS=r'''/* 0.85: the Map and the Book join the tab bar when they have something in them. */
const tabWas={};
function tabOpen(k){
  const on=k==='map'?(Object.keys(state.curios||{}).length>0||Object.keys(state.explore||{}).length>0||dayN()>=4)
    :(entryDays().size>=2||dayN()>=4);
  if(tabWas[k]===false&&on)setTimeout(()=>toast(k==='map'?'The Map is in your tab bar now.':'Your book is in your tab bar now.'),900);
  tabWas[k]=on;return on;}
'''
rep("function renderNav(){",TABS+"function renderNav(){")
rep("document.querySelectorAll('.tab').forEach(b=>b.addEventListener('click',",
    "$('#btnSet').addEventListener('click',()=>{if(tab!=='settings'){ui.setFrom=tab;document.querySelector('.tab[data-tab=\"settings\"]').click();}else{const t=document.querySelector(`.tab[data-tab=\"${ui.setFrom||'today'}\"]`);(t&&!t.hidden?t:document.querySelector('.tab[data-tab=\"today\"]')).click();}$('#btnSet').focus();});\n"
    "document.querySelectorAll('.tab').forEach(b=>b.addEventListener('click',")
rep(".hgrid{margin-top:8px}",".top{position:relative}.topset{position:absolute;top:0;right:-6px;width:44px;height:44px;display:grid;place-items:center;background:none;border:0;color:var(--muted);padding:0;z-index:2}.topset svg{width:24px;height:24px}html.jr .topset{color:inherit;opacity:.8}\n.top h1{padding-right:44px}\nhtml.jr .tabs-in{justify-content:center}html.jr .tabs .tab{max-width:104px}\n.hgrid{margin-top:8px}")

# 3. one share sheet
rep("${c?`<button class=\"chip\" id=\"hVisit\">Send ${esc(n)} to visit a friend</button>`:''}","${c?'<button class=\"chip\" id=\"hSend\">Send something to a friend</button>':''}")
SEND=r'''/* 0.85: one place to send things. Visits, gifts and statue links keep their own sheets. */
function openSendHub(c){
  const n=esc(c.nick||c.name),st=statues(),gifts=haveN()>0||GIFT_F.some(fgMade);
  openSheet(`<h2>Send something to a friend</h2><p class="muted small">Your friend gets a link that opens in their own Forgelings. Nothing leaves here: you keep everything.</p>
  <div class="stack epl"><button class="outline" data-send="visit">A visit from ${n}</button>${gifts?'<button class="outline" data-send="gift">A curio or a charm</button>':''}${st.map(s=>`<button class="outline" data-send="st" data-cid="${s.id}">${esc(s.nick||s.name)}’s statue, to look at</button>`).join('')}</div>
  <div class="row" style="justify-content:center"><button class="ghost" data-close>Not now</button></div>`);}
modal.addEventListener('click',e=>{const b=e.target.closest('[data-send]');if(!b)return;const k=b.dataset.send,c=slotCards()[hf.sel];closeModal();
  if(k==='visit'&&c)openVisitSend(c);else if(k==='gift')openGiftSend(c);else if(k==='st')statueLinkSend(cardById(+b.dataset.cid));});
'''
rep("function openVisitSend(c){",SEND+"function openVisitSend(c){")
rep("  if(b.id==='hVisit'){openVisitSend(c);return;}","  if(b.id==='hVisit'){openVisitSend(c);return;}\n  if(b.id==='hSend'){openSendHub(c);return;}")

# 4. games list without bests
rep("<span>${esc(n)} plays${best?`. Best: ${unitOf(G,best)}`:''}${pr}</span>","<span>${esc(n)} plays</span>")
rep("<p class=\"rv-hint\">${G.h}${best?` Best: ${unitOf(G,best)}.`:''}</p>","<p class=\"rv-hint\">${G.h}</p>")

out=os.environ.get('OUT','work.html'); open(out,'w').write(S)
js=re.findall(r'<script>([\s\S]*?)</script>',S); open('/tmp/chk85.js','w').write('\n;\n'.join(js))
r=subprocess.run(['node','--check','/tmp/chk85.js'],capture_output=True,text=True); print('node --check',r.returncode,r.stderr[:600],'->',out)
