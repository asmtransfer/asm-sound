import pathlib
p=next(pathlib.Path('source').glob('**/app/src/main/assets/index.html'))
s=p.read_text()
js=""";(()=>{let mode=localStorage.getItem('asmFPS')||'auto';const anchor=$('color');if(!anchor)return;const row=document.createElement('label');row.style.cssText='display:grid;gap:6px;margin:12px 0';row.append(document.createTextNode('Плавность анимации'));const sel=document.createElement('select');for(const [v,n] of [['auto','Авто (30–60 FPS)'],['30','30 FPS · экономия'],['60','60 FPS · плавность']])sel.add(new Option(n,v));sel.value=mode;sel.onchange=()=>{mode=sel.value;localStorage.setItem('asmFPS',mode)};row.append(sel);anchor.parentElement.insertAdjacentElement('afterend',row);const original=draw;let last=0,avg=16,previous=0;draw=function(t){if(document.hidden){last=0;previous=0;requestAnimationFrame(draw);return}if(previous)avg=avg*.95+Math.min(100,t-previous)*.05;previous=t;const interval=mode==='30'||(mode==='auto'&&avg>22)?1000/30:1000/60;if(last&&t-last<interval-2){requestAnimationFrame(draw);return}last=t;original(t)};document.addEventListener('visibilitychange',()=>{last=0;previous=0;avg=16});})();"""
i=s.rfind('</script>')
assert i>=0
s=s[:i]+js+s[i:]
p.write_text(s)
