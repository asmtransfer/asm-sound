import pathlib
p=next(pathlib.Path('source').glob('**/app/src/main/assets/index.html'))
s=p.read_text()
js=""";(()=>{let scope=null;try{scope=JSON.parse(localStorage.getItem('asmPlaybackScope')||'null')}catch{}window.asmSelectPlayback=function(keys){cancelFade();scope=keys;localStorage.setItem('asmPlaybackScope',JSON.stringify(scope))};const indices=()=>scope?scope.map(k=>tracks.findIndex(f=>trackKey(f)===k)).filter(i=>i>=0):[];const oldNext=nextIndex;nextIndex=function(){const pool=indices();if(!scope||!pool.length)return oldNext();const candidate=oldNext();const sequential=pool[(pool.indexOf(idx)+1)%pool.length];const shuffle=document.getElementById('shuffle');if(shuffle&&(shuffle.checked||shuffle.classList.contains('active'))){const others=pool.filter(i=>i!==idx);return others.length?others[Math.floor(Math.random()*others.length)]:idx}return sequential};const prev=$('prev');if(prev){const oldPrev=prev.onclick;prev.onclick=function(e){const pool=indices();if(!scope||!pool.length)return oldPrev?.call(this,e);load(pool[(pool.indexOf(idx)-1+pool.length)%pool.length])}}})();"""
i=s.rfind('</script>')
s=s[:i]+js+s[i:]
p.write_text(s)
