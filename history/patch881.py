# 0.88.1: "How much do you have today?" gets a line under it (Hunter asked whether it meant time):
#   "Time and energy, roughly. Every size counts the same."
import re,subprocess,os
S=open(os.environ.get('BASE','base88.html')).read()
def rep(old,new,n=1):
    global S
    c=S.count(old); assert c==n,(c,n,old[:90]); S=S.replace(old,new)
rep("const VERSION='prototype 0.88'","const VERSION='prototype 0.88.1'")
rep("<title>Forgelings (prototype 0.88)</title>","<title>Forgelings (prototype 0.88.1)</title>")
rep('<p class="small" id="chzL">How much do you have today?</p><div class="chips">',
    '<p class="small" id="chzL">How much do you have today?</p><p class="muted small chzh" id="chzH">Time and energy, roughly. Every size counts the same.</p><div class="chips">')
rep('<div class="chsize" role="group" aria-labelledby="chzL">','<div class="chsize" role="group" aria-labelledby="chzL" aria-describedby="chzH">')
rep(".chsize{margin:10px 0 4px}.chsize p{margin:0 0 6px}",".chsize{margin:10px 0 4px}.chsize p{margin:0 0 6px}.chsize .chzh{margin:-4px 0 8px}")
out=os.environ.get('OUT','work.html'); open(out,'w').write(S)
js=re.findall(r'<script>([\s\S]*?)</script>',S); open('/tmp/chk881.js','w').write('\n;\n'.join(js))
r=subprocess.run(['node','--check','/tmp/chk881.js'],capture_output=True,text=True); print('node --check',r.returncode,r.stderr[:600],'->',out)
