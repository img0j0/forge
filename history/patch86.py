# 0.86: a card that fits your day, and notes sealed for later (discovery run, items 7 and 10).
#  1. The choose sheet asks "How much do you have today?" (A little / Some / Plenty). The calling's words follow:
#     TASK_SMALL (a minute or two) or TASK_FULL (a proper go); Some keeps the usual words. Earning is the same for all
#     three. Saved as state.choices.size for today's deal only; a card from your pocket keeps its own words.
#  2. Notes for later: at the back of the book, write to yourself and seal it for a month, three, six or a year
#     (state.sealed=[{w,o,t,r}], up to 20 waiting). On its day it comes to Today as the look-back line (before everything else: it is rare and its day matters).
import re,subprocess,os
S=open(os.environ.get('BASE','base85.html')).read()
def rep(old,new,n=1):
    global S
    c=S.count(old); assert c==n,(c,n,old[:90]); S=S.replace(old,new)
rep("const VERSION='prototype 0.85'","const VERSION='prototype 0.86'")
rep("<title>Forgelings (prototype 0.85)</title>","<title>Forgelings (prototype 0.86)</title>")

# 1. size
SIZES=r'''/* 0.86: each calling in two more sizes. A little = a minute or two; Plenty = a proper go. Some = the usual words. */
const TASK_SMALL=[`Cross one tiny thing off your list, or decide it can wait.`,`Name the one task that matters most today. Just name it.`,`Give one thing five quiet minutes, with everything else closed.`,
 `Send one short reply you have been holding on to.`,`Send someone a one-line hello.`,`Open the thing you have been avoiding. Just open it.`,`Do one small silly thing, just for a minute.`,
 `Fix one tiny thing in something you made.`,`Take three slow breaths with your eyes closed.`,`Write down the thing you have been meaning to say.`,
 `Notice one small annoyance and write it down for later.`,`Look up and notice three things around you.`];
const TASK_FULL=[`Clear out one whole corner of your life: a list, an inbox or a shelf.`,`Do the one task that makes the rest easier, then set up tomorrow around it.`,`Give one thing a full hour with everything else closed.`,
 `Finish something and send it today: imperfect, and done.`,`Call someone you miss, or make a plan to see them.`,`Spend half an hour on the thing you have been putting off.`,`Give yourself an hour of play, with nothing to show for it.`,
 `Take one thing you made and give it a careful second pass.`,`Take a twenty-minute walk with nothing in your ears.`,`Have the conversation you have been avoiding.`,
 `Fix the small annoyance that keeps coming back, for good.`,`Spend a whole meal and a walk with your phone put away.`];
const SIZE_K=['little','some','plenty'];
const daySize=()=>{const ch=state.choices;return ch&&ch.date===state.date&&SIZE_K.includes(ch.size)?ch.size:'some';};
'''
rep("function taskFor(v,k){const V=VECTORS[v];if(!V)return '';",SIZES+"function taskFor(v,k,z){const V=VECTORS[v];if(!V)return '';if(z==='little'&&TASK_SMALL[v])return TASK_SMALL[v];if(z==='plenty'&&TASK_FULL[v])return TASK_FULL[v];")
rep("return o?o.text:taskFor(state.todayV,typeof cd==='string'?cd:state.date);}","return o?o.text:typeof cd==='string'?taskFor(state.todayV,cd):taskFor(state.todayV,state.date,daySize());}")
rep("const choiceTask=c=>{const o=c.o!=null?(state.owns||[]).find(x=>x.id===c.o):null;return o?o.text:taskFor(c.v,c.d||state.date);};",
    "const choiceTask=c=>{const o=c.o!=null?(state.owns||[]).find(x=>x.id===c.o):null;return o?o.text:c.d?taskFor(c.v,c.d):taskFor(c.v,state.date,daySize());};")
rep("${pkc}<div class=\"chrow\">",
    "<div class=\"chsize\" role=\"group\" aria-labelledby=\"chzL\"><p class=\"small\" id=\"chzL\">How much do you have today?</p><div class=\"chips\">${[['little','A little'],['some','Some'],['plenty','Plenty']].map(([k,l])=>`<button class=\"chip\" data-chz=\"${k}\" aria-pressed=\"${daySize()===k}\">${l}</button>`).join('')}</div></div>${pkc}<div class=\"chrow\">")
rep("modal.addEventListener('click',e=>{const b=e.target.closest('[data-ep]');",
    "modal.addEventListener('click',e=>{const z=e.target.closest('[data-chz]');if(!z||!state.choices)return;state.choices.size=z.dataset.chz;save();sfx('select');\n  modal.querySelectorAll('[data-chz]').forEach(b=>b.setAttribute('aria-pressed',String(b===z)));chooseSync();});\n"
    "modal.addEventListener('click',e=>{const b=e.target.closest('[data-ep]');")
rep("if(!ok)s.choices=null;else{","if(!ok)s.choices=null;else{if(ch.size!==undefined&&!['little','some','plenty'].includes(ch.size))delete ch.size;")
rep(".hgrid{margin-top:8px}",".chsize{margin:10px 0 4px}.chsize p{margin:0 0 6px}.chsize .chips{display:flex;gap:8px;flex-wrap:wrap}.chsize .chip{min-height:44px;flex:1;justify-content:center;text-align:center}.chsize.slw .chips{display:grid;grid-template-columns:1fr 1fr}\n.sealq{font:700 22px/1.35 var(--hand,cursive);margin:12px 0;white-space:pre-wrap;overflow-wrap:anywhere}.seall{list-style:none;padding:0;margin:12px 0}.seall li{padding:8px 0;border-top:1px dotted var(--line)}\n.hgrid{margin-top:8px}")

# 2. sealed notes
SEAL=r'''/* 0.86: notes for later. The text stays sealed (never shown) until its day. */
const SEAL_W=[[30,'In a month'],[91,'In three months'],[182,'In six months'],[365,'In a year']];
const addDaysK=(k,n)=>{const d=new Date(k+'T12:00:00');d.setDate(d.getDate()+n);return dkey(d);};
const sealDue=()=>(state.sealed||[]).map((x,i)=>[x,i]).filter(([x])=>!x.r&&x.o<=state.date);
function sealSub(){const w=(state.sealed||[]).filter(x=>!x.r&&x.o>state.date).sort((a,b)=>a.o<b.o?-1:1);
  return w.length?`The next one opens ${dateLabel(w[0].o)}`:'Write to yourself; the book keeps it closed';}
function openSeal(){
  const L=state.sealed||[],wait=L.filter(x=>!x.r&&x.o>state.date).sort((a,b)=>a.o<b.o?-1:1),read=L.filter(x=>x.r).sort((a,b)=>a.r<b.r?1:-1);ui.slw=ui.slw||91;
  openSheet(`<h2>Notes for later</h2><p class="muted small">Write to yourself. The book keeps the note sealed until the day you choose, then brings it to Today.</p>
  <label class="field"><span>Your note</span><textarea id="slIn" maxlength="280" rows="4" placeholder="Something you want to remember"></textarea></label>
  <div class="chsize slw" role="group" aria-labelledby="slwL"><p class="small" id="slwL">When should it open?</p><div class="chips">${SEAL_W.map(([d,l])=>`<button class="chip" data-slw="${d}" aria-pressed="${ui.slw===d}">${l}</button>`).join('')}</div></div>
  <div class="stack"><button class="primary" id="slGo">Seal it</button></div>
  ${wait.length?`<h3 class="small">Still sealed</h3><ul class="seall">${wait.map(x=>`<li class="muted small">Sealed ${dateLabel(x.w)}. Opens ${dateLabel(x.o)}.</li>`).join('')}</ul>`:''}
  ${read.length?`<h3 class="small">Opened</h3><ul class="seall">${read.map(x=>`<li><span class="muted small">Written ${dateLabel(x.w)}</span><p class="sealq">${esc(x.t)}</p></li>`).join('')}</ul>`:''}
  <div class="row" style="justify-content:center"><button class="ghost" data-close>Not now</button></div>`);}
function openSealed(i){const x=(state.sealed||[])[i];if(!x)return;x.r=state.date;save();sfx('select');
  openSheet(`<h2>A note you sealed</h2><p class="muted small">Written ${dateLabel(x.w)}, sealed until today.</p><p class="sealq">${esc(x.t)}</p><div class="row" style="justify-content:center"><button class="primary" data-close>Keep it in the book</button></div>`);}
'''
rep("function bkRow(id,ic,t,sub){",SEAL+"function bkRow(id,ic,t,sub){")
SEAL_L=r'''modal.addEventListener('click',e=>{const w=e.target.closest('[data-slw]');if(w){ui.slw=+w.dataset.slw;modal.querySelectorAll('[data-slw]').forEach(b=>b.setAttribute('aria-pressed',String(b===w)));sfx('select');return;}
  if(e.target.closest('#slGo')){const t=($('#slIn').value||'').trim().slice(0,280);if(!t){sfx('no');$('#slIn').focus();return;}
    state.sealed=(state.sealed||[]);if(state.sealed.filter(x=>!x.r).length>=20){toast('Twenty notes are already waiting. Let one open first.');return;}
    const o=addDaysK(state.date,ui.slw||91);state.sealed.push({w:state.date,o,t});save();closeModal();sfx('save');toast(`Sealed. The book will bring it back ${dateLabel(o)}.`);renderChronicle();}});
'''
rep("modal.addEventListener('click',e=>{const b=e.target.closest('[data-ep]');",SEAL_L+"modal.addEventListener('click',e=>{const b=e.target.closest('[data-ep]');")
rep("    bkRow('jWeek',wk,'This week','The Scribe reads your week back'),","    bkRow('bkSeal',ENVELOPE,'Notes for later',sealSub()),\n    bkRow('jWeek',wk,'This week','The Scribe reads your week back'),")
rep("  if(e.target.closest('#jSeasons')){openCSheet(seasonsHTML());return;}","  if(e.target.closest('#jSeasons')){openCSheet(seasonsHTML());return;}\n  if(e.target.closest('#bkSeal')){openSeal();return;}")
rep("  {const LB=['btnClose','btnLetter','btnYear','btnZine','btnOtd'],",
    "  {const sd=sealDue()[0];if(sd)rows.unshift(row('btnSealed',ENVELOPE,'A note you sealed',`Written ${dateLabel(sd[0].w)}. It opens today.`,'',true));}\n  {const LB=['btnSealed','btnClose','btnLetter','btnYear','btnZine','btnOtd'],")
rep("  else if(b.id==='btnLetter'){","  else if(b.id==='btnSealed'){const d=sealDue()[0];if(d){openSealed(d[1]);renderToday();}}\n  else if(b.id==='btnLetter'){")
rep("   s.letters=(Array.isArray(s.letters)?s.letters:[])",
    "   s.sealed=(Array.isArray(s.sealed)?s.sealed:[]).filter(x=>x&&typeof x.t==='string'&&x.t.trim()&&typeof x.w==='string'&&DK.test(x.w)&&typeof x.o==='string'&&DK.test(x.o)).slice(-200).map(x=>Object.assign({w:x.w,o:x.o,t:x.t.slice(0,280)},typeof x.r==='string'&&DK.test(x.r)?{r:x.r}:{}));\n   s.letters=(Array.isArray(s.letters)?s.letters:[])")

out=os.environ.get('OUT','work.html'); open(out,'w').write(S)
js=re.findall(r'<script>([\s\S]*?)</script>',S); open('/tmp/chk86.js','w').write('\n;\n'.join(js))
r=subprocess.run(['node','--check','/tmp/chk86.js'],capture_output=True,text=True); print('node --check',r.returncode,r.stderr[:600],'->',out)
