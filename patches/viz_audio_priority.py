import pathlib
p=next(pathlib.Path('source').glob('**/app/src/main/assets/index.html'))
s=p.read_text()
# Keep original beat analysis and frame scheduling, skip its canvas paths for alternate modes.
a="g.strokeStyle=col;g.shadowColor=col;"
assert a in s
s=s.replace(a,"if(window.asmAlternateViz){requestAnimationFrame(draw);return}"+a,1)
a="draw=function(t){old(t);if(idx!==last)"
assert a in s
s=s.replace(a,"draw=function(t){window.asmAlternateViz=cfg.style!=='Original';old(t);if(idx!==last)",1)
s=s.replace("const w=c.width,h=c.height,x=w/2","an.getByteFrequencyData(data);const w=c.width,h=c.height,x=w/2",1)
s=s.replace("Math.min(devicePixelRatio||1,2)","Math.min(devicePixelRatio||1,1.25)",1)
s=s.replace("g.shadowBlur=Math.min(18,R*.07)*(0.5+hit)","g.shadowBlur=0")
s=s.replace("for(let j=0;j<12;j++)","for(let j=0;j<6;j++)",1)
s=s.replace("for(let i=0;i<=w;i+=3)","for(let i=0;i<=w;i+=6)",1)
s=s.replace("g.shadowBlur=(8+22*energy*p)*b","g.shadowBlur=0",1)
s=s.replace("let mode=localStorage.getItem('asmFPS')||'auto'","let mode=localStorage.getItem('asmFPSv2')||'30'")
s=s.replace("localStorage.setItem('asmFPS',mode)","localStorage.setItem('asmFPSv2',mode)")
s=s.replace("[['auto','Авто (30–60 FPS)'],['30','30 FPS · экономия'],['60','60 FPS · плавность']]","[['off','Без анимации'],['20','20 FPS · минимум нагрузки'],['auto','Авто (30–60 FPS)'],['30','30 FPS · экономия'],['60','60 FPS · плавность']]")
s=s.replace("if(document.hidden){last=0;previous=0;requestAnimationFrame(draw);return}","if(document.hidden||mode==='off'){last=0;previous=0;if(mode==='off'){g.clearRect(0,0,c.width,c.height)}requestAnimationFrame(draw);return}")
s=s.replace("const interval=mode==='30'","const interval=mode==='20'?50:mode==='30'")
s=s.replace("function sync(t){const raw=","let lastSync=0;function sync(t){if(document.hidden||t-lastSync<125){requestAnimationFrame(sync);return}lastSync=t;const raw=",1)
s=s.replace("Array.from(document.querySelectorAll('button')).find(b=>/^Медиатека/.test(b.textContent.trim()))","$('library')",1)
p.write_text(s)
