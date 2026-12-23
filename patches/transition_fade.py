import pathlib
p=next(pathlib.Path('source').glob('**/app/src/main/assets/index.html'))
s=p.read_text()
needle='master.connect(limiter);limiter.connect(ctx.destination);'
assert needle in s
s=s.replace(needle,'master.connect(limiter);asmTransitionGain=ctx.createGain();limiter.connect(asmTransitionGain);asmTransitionGain.connect(ctx.destination);')
i=s.rfind('</script>')
js=""";var asmTransitionGain;(()=>{let seconds=5;try{seconds=Number(localStorage.getItem('asmTransitionSeconds')??5)}catch{}const row=document.createElement('label');row.style.cssText='display:grid;gap:6px;margin:12px 0';row.append(document.createTextNode('Плавное начало и конец песни'));const sel=document.createElement('select');for(const n of [0,1,3,5,10])sel.add(new Option(n?n+' сек.':'Выключено',String(n)));sel.value=String(seconds);sel.onchange=()=>{seconds=Number(sel.value);localStorage.setItem('asmTransitionSeconds',String(seconds))};row.append(sel);$('preset').parentElement.append(row);let lastDeck=null,lastSrc='',lastTime=0;setInterval(()=>{if(!asmTransitionGain||!ctx||!a)return;const duration=a.duration,t=a.currentTime||0;let v=1;if(seconds>0&&Number.isFinite(duration)&&duration>0){const span=Math.min(seconds,duration/2);v=Math.max(0,Math.min(1,t/span,(duration-t)/span));v=Math.sin(v*Math.PI/2)}if(typeof fade!=='undefined'&&fade)v=1;const now=ctx.currentTime;const changed=lastDeck!==a||lastSrc!==a.src;if(changed&&seconds>0&&t<.5){asmTransitionGain.gain.cancelScheduledValues(now);asmTransitionGain.gain.setValueAtTime(0,now)}asmTransitionGain.gain.setTargetAtTime(v,now,.035);lastDeck=a;lastSrc=a.src;lastTime=t},50)})();"""
s=s[:i]+js+s[i:]
p.write_text(s)
