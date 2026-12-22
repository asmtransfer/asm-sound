import pathlib
p=next(pathlib.Path('source').glob('**/app/src/main/assets/index.html'))
s=p.read_text()
old="let boost=enabled?Math.max(0,...eqValues):0;headroom.gain.setTargetAtTime(Math.pow(10,-boost*.35/20),t,.025);"
assert old in s
s=s.replace(old,"let boost=enabled?Math.max(0,...eqValues):0;let extra=Number($('volumeBoost').value);let safe=asmDSP.safe?Math.max(0,boost+extra+asmDSP.bass+asmDSP.clear-2):boost*.35;headroom.gain.setTargetAtTime(Math.pow(10,-safe/20),t,.025);if(asmBass){asmBass.gain.setTargetAtTime(asmDSP.bass,t,.04);asmClear.gain.setTargetAtTime(asmDSP.clear,t,.04)}")
old="function setupSound(src){headroom=ctx.createGain();"
assert old in s
s=s.replace(old,"let asmDSP={safe:true,bass:0,clear:0},asmBass,asmClear;try{Object.assign(asmDSP,JSON.parse(localStorage.getItem('asmDSP')||'{}'))}catch{}function setupSound(src){headroom=ctx.createGain();")
old="let last=headroom;filters=freqs.map"
assert old in s
s=s.replace(old,"asmBass=ctx.createBiquadFilter();asmBass.type='lowshelf';asmBass.frequency.value=85;asmClear=ctx.createBiquadFilter();asmClear.type='highshelf';asmClear.frequency.value=3500;headroom.connect(asmBass);asmBass.connect(asmClear);let last=asmClear;filters=freqs.map")
js=""";(()=>{const anchor=$('preset');if(!anchor)return;const panel=document.createElement('div');panel.style.cssText='display:grid;gap:10px;margin:12px 0';const title=document.createElement('strong');title.textContent='Качество звука';panel.append(title);const save=()=>{localStorage.setItem('asmDSP',JSON.stringify(asmDSP));applySound()};for(const [key,name] of [['bass','Deep Bass'],['clear','Clear Sound']]){const row=document.createElement('label');row.style.cssText='display:grid;gap:5px';const text=document.createElement('span');const r=document.createElement('input');r.type='range';r.min=0;r.max=6;r.step=1;r.value=asmDSP[key];const update=()=>{text.textContent=name+' · +'+r.value+' дБ'};r.oninput=()=>{asmDSP[key]=Number(r.value);update();save()};update();row.append(text,r);panel.append(row)}const row=document.createElement('label');const check=document.createElement('input');check.type='checkbox';check.checked=asmDSP.safe;check.onchange=()=>{asmDSP.safe=check.checked;save()};row.append(check,document.createTextNode(' Автоматический запас громкости'));panel.append(row);anchor.parentElement.insertAdjacentElement('afterend',panel)})();"""
i=s.rfind('</script>')
assert i>=0
s=s[:i]+js+s[i:]
p.write_text(s)
