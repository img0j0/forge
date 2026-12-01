# 0.88: an easy Forge, and three quick fixes (Hunter, November 30: "we want the app to feel easy to use and navigate").
#  1. The Forge spends embers only. Recipes ask for curios you have FOUND and never use them up: a charm or ward
#     needs two of its realm's curios found, a relic all four, the Crossing Lantern a fully charted realm and curios
#     found in three realms; the bell, compass, kettle, stand and chimes need embers alone. Spares no longer matter.
#  2. The Forge sheet shows Ready to make (up to three; a ready piece shows just its Make button) and Next up (the two closest), with everything else under "All pieces"
#     in three groups (Charms, By the fire, Relics); statues stay their own section.
#  3. The month mirror no longer counts: "Not the first time this month you've ...".
#  4. A lone Forgeling at the Hearth sits beside the fire, not on it.
#  5. A finished day with no photo and no words of your own folds "Add a photo postcard" (and its explanation) and
#     "Add your own words" into one "Add to today's page" sheet, like 0.84's "Edit today's page".
import re,subprocess,os
S=open(os.environ.get('BASE','base87.html')).read()
def rep(old,new,n=1):
    global S
    c=S.count(old); assert c==n,(c,n,old[:90]); S=S.replace(old,new)
rep("const VERSION='prototype 0.87'","const VERSION='prototype 0.88'")
rep("<title>Forgelings (prototype 0.87)</title>","<title>Forgelings (prototype 0.88)</title>")

# 1. embers only
i=S.index("function fgCan(r){");j=S.index("function fgSmith(){")
S=S[:i]+r'''/* 0.88: embers are the only thing the Forge spends. Requirements are curios found, never used up. */
const foundIn=t=>rCurios(t).filter(x=>state.curios[x.id]).length;
const foundRealms=()=>[0,1,2,3,4].filter(t=>foundIn(t)>0).length;
function fgReq(r){if(r.rt!==undefined)return foundIn(r.rt)===4&&(r.rt<5||hasLantern());if(r.multi)return chartedCount()>=1&&foundRealms()>=r.multi;if(r.ti!==undefined)return foundIn(r.ti)>=2;return true;}
function fgCan(r){return !fgMade(r.id)&&embers()>=r.emb&&fgReq(r);}
function fgGap(r){const e=Math.max(0,r.emb-embers());let q=0;if(r.rt!==undefined)q=4-foundIn(r.rt);else if(r.multi)q=Math.max(0,r.multi-foundRealms())+(chartedCount()?0:3);else if(r.ti!==undefined)q=Math.max(0,2-foundIn(r.ti));return e+q*3;}
function fgNeeds(r){const e=embers();
  if(r.rt!==undefined){const k=foundIn(r.rt);return `Needs ${r.emb} embers and all four ${mapName(r.rt)} curios found (you have ${e} and ${k}).`;}
  if(r.multi){const k=foundRealms();return `Needs ${r.emb} embers, a fully charted realm, and curios found in ${r.multi} realms (you have ${e}, ${chartedCount()?'a charted realm':'no realm fully charted yet'}, and ${k}).`;}
  if(r.ti!==undefined){const k=foundIn(r.ti);return `Needs ${r.emb} embers and two ${mapName(r.ti)} curios found (you have ${e} and ${k}).`;}
  return `Needs ${r.emb} embers (you have ${e}).`;}
'''+S[j:]
i=S.index("function openForge(){");j=S.index("function fgMake(id){")
S=S[:i]+r'''function fgRow(r){const f=fgState(),s=fgSmith(),ok=fgMade(r.id),can=fgCan(r),L=f.log[r.id];
  return `<li class="${ok?'on':can?'can':''}"><span class="fi" aria-hidden="true">${fgImg(r.id,30)}</span><span><b>${esc(r.name)}</b><small>${r.what?`${r.kind}. ${esc(r.what)}`:r.kind}</small><small>${ok?(L&&L.by?`${L.gift?'A gift from':'Forged by'} ${esc(L.by)}, ${esc(dateLabel(L.at))}.`:'Made.'):can?'':esc(fgNeeds(r))}</small></span>${!ok&&can&&s?`<button class="chip" data-fmake="${r.id}">Make it</button>`:''}</li>`;}
function openForge(){
  const s=fgSmith(),e=embers(),L=fgList(),todo=L.filter(r=>!fgMade(r.id)),ready=todo.filter(fgCan),next=todo.filter(r=>!fgCan(r)).sort((a,b)=>fgGap(a)-fgGap(b)).slice(0,2);
  const GR=[['Charms',r=>r.kind==='Keepsake'],['By the fire',r=>r.kind==='Tool'||r.kind==='Hearth'],['Relics',r=>r.kind==='Relic']];
  const all=GR.map(([t,f])=>{const g=L.filter(f);return g.length?`<h3 class="fgh3">${t}</h3><ul class="furn forgel">${g.map(fgRow).join('')}</ul>`:'';}).join('');
  openSheet(`<h2>The Forge</h2><p class="muted small">${e} ${e===1?'ember':'embers'}.${s?` Whoever helps signs the piece. Today that is ${esc(s.nick||s.name)}.`:' Seat a Forgeling by the fire to help.'}</p>
    <p class="muted small">Embers come from the days you do your small thing. Making something never uses up your curios.</p>
    ${ready.length?`<h3 class="fgh3">Ready to make</h3><ul class="furn forgel">${ready.slice(0,3).map(fgRow).join('')}</ul>${ready.length>3?'<p class="muted small">More are ready under All pieces.</p>':''}`:''}${next.length?`<h3 class="fgh3">Next up</h3><ul class="furn forgel">${next.map(fgRow).join('')}</ul>`:''}${!todo.length?'<p class="small">Everything the Forge can make is made.</p>':''}
    <details class="more fgall"><summary>All pieces</summary>${all}<p class="muted small">${esc(FG_KIND.Keepsake)}</p></details>${GIFT_F.some(fgMade)?'<button class="outline" id="fgGift" style="margin-top:8px;width:100%">Send a charm to a friend</button>':''}${statueForgeHTML()}
    <div class="row" style="justify-content:center"><button class="ghost" data-close>Close</button></div>`);
  tipFade('forge',document.querySelectorAll('#modal p.muted.small')[1]);
}
'''+S[j:]
rep("""  const f=fgState();let need=r.sp;const used=[];
  if(r.rt!==undefined){rCurios(r.rt).forEach(x=>{state.curios[x.id].n--;need--;used.push(x.name.toLowerCase());});}
  else if(r.multi){spareRealms().sort((a,b)=>spareTotal(b)-spareTotal(a)).slice(0,r.multi).forEach(t=>{const x=spareList(t)[0];state.curios[x.id].n--;need--;used.push(x.name.toLowerCase());});}
  else{const sl=spareList(r.ti);for(let guard=0;need>0&&guard<40;guard++)sl.forEach(x=>{if(need>0&&state.curios[x.id].n>1){state.curios[x.id].n--;need--;used.push(x.name.toLowerCase());}});}
""","  const f=fgState(),used=[];\n")
rep("  const cnt={};used.forEach(u=>cnt[u]=(cnt[u]||0)+1);const ul=Object.keys(cnt).map(k=>cnt[k]>1?`${k} ×${cnt[k]}`:k).join(', ');\n","")
rep("<p class=\"muted small center\">Made with ${esc(ul)} and ${r.emb} embers. ","<p class=\"muted small center\">Made with ${r.emb} embers. ")
rep("<p class=\"muted small\">${made?`${made} of ${fgList().length} pieces made.`:'Nothing forged yet.'} Embers come from the days you show up. Spare curios are the rest, never your last one.</p>",
    "<p class=\"muted small\">${made?'Whoever helps signs each piece.':'Nothing forged yet.'} Embers come from the days you show up, and the Forge never uses up your curios.</p>")
rep("${rec.n>1?'You have '+rec.n+', '+(rec.n-1)+' spare. Spares can go to the Forge, never your last one.':''}","${rec.n>1?`You have ${rec.n}.`:''}")
rep(".hgrid{margin-top:8px}",".fgh3{margin:14px 0 2px;font-size:18px}.fgall{margin-top:12px}\n.hgrid{margin-top:8px}")

# 3. mirror without a count
rep("return n===1?`That's the first time this month you've ${DID[v]}.`:`That's ${n} times this month you've ${DID[v]}.`;",
    "return n===1?`That's the first time this month you've ${DID[v]}.`:`Not the first time this month you've ${DID[v]}.`;")
rep("/* How many times this calendar month the person has done today's kind of thing. */","/* Whether this is the first time this calendar month the person has done today's kind of thing (0.88: no count). */")

# 4. a lone Forgeling beside the fire
rep("const PLACE=(n,i)=>n===1?[48,22]:","const PLACE=(n,i)=>n===1?[22,24]:")

# 5. one "Add to today's page"
rep("if(s==='done')hero=epFold(hero,!!jr);","if(s==='done')hero=addFold(epFold(hero,!!jr),!!jr);")
ADD=r'''/* 0.88: with no photo and no words yet, the two adds fold into one sheet (the same hidden-button pattern). */
function addFold(h,jr){
  if(jr||h.includes('id="pcDel"')||h.includes('class="ephid"')||!h.includes('id="pcAdd"')||!h.includes('id="btnMargin"'))return h;let hid='';
  h=h.replace(/<div class="pctoday"><button [^>]*id="pcAdd"[^>]*>[^<]*<\/button><p [^>]*>[^<]*<\/p><\/div>/,m=>{hid+=m.match(/<button [^>]*id="pcAdd"[^>]*>[^<]*<\/button>/)[0];return '';});
  h=h.replace(/<button [^>]*id="btnMargin"[^>]*>[^<]*<\/button>/,m=>{hid+=m;return '';});
  if(!hid.includes('pcAdd')||!hid.includes('btnMargin'))return h;
  return h+`<button class="ghost marginlink" id="btnAddPage">Add to today’s page</button><div class="ephid" hidden>${hid}</div>`;}
'''
rep("function openEditPage(){",ADD+"function openEditPage(add){")
rep("openSheet(`<h2>Edit today’s page</h2><div class=\"stack epl\">",
    "openSheet(`${add?'<h2>Add to today’s page</h2><p class=\"muted small\">A photo becomes a little pixel postcard; only that tiny picture is kept, on this device.</p>':'<h2>Edit today’s page</h2>'}<div class=\"stack epl\">")
rep("  if(b.id==='btnEditPage'){openEditPage();return;}","  if(b.id==='btnEditPage'){openEditPage();return;}\n  if(b.id==='btnAddPage'){openEditPage(true);return;}")

out=os.environ.get('OUT','work.html'); open(out,'w').write(S)
js=re.findall(r'<script>([\s\S]*?)</script>',S); open('/tmp/chk88.js','w').write('\n;\n'.join(js))
r=subprocess.run(['node','--check','/tmp/chk88.js'],capture_output=True,text=True); print('node --check',r.returncode,r.stderr[:600],'->',out)
