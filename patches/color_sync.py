import pathlib,re
p=next(pathlib.Path('source').glob('**/app/src/main/assets/index.html'))
s=p.read_text()
# Capture the actual color used by the original renderer and use it for all added styles.
js=""";(()=>{const picker=$('color'),rgb=$('rgb');if(!picker||!rgb)return;const probe=document.createElement('canvas').getContext('2d');let last='';function sync(t){const raw=rgb.checked?'hsl('+((t*.045)%360)+',90%,65%)':picker.value;probe.fillStyle=raw;const v=probe.fillStyle;const light=document.body.classList.contains('asmLight')&&!carMode;const key=v+light;if(key!==last){last=key;const root=document.documentElement;root.style.setProperty('--asm-settings-accent',v);let a=/^#[0-9a-f]{6}$/i.test(v)?[1,3,5].map(i=>parseInt(v.slice(i,i+2),16)):null;if(a){const mix=light?.25:.45;root.style.setProperty('--asm-readable-accent','rgb('+a.map(n=>Math.round(n*(1-mix)+(light?0:255)*mix)).join(',')+')')}else root.style.setProperty('--asm-readable-accent',v);root.style.setProperty('--asm-live-color',v)}const ref=Array.from(document.querySelectorAll('button')).find(b=>/^Медиатека/.test(b.textContent.trim()));if(ref){const actual=getComputedStyle(ref).color;for(const el of document.querySelectorAll('label.asmMusicAdd'))el.style.setProperty('color',actual,'important')}requestAnimationFrame(sync)}const style=document.createElement('style');style.textContent='body #asmSettingsPage strong,body #asmSettingsPage button,body #asmSettingsPage button *,body label.asmMusicAdd{color:var(--asm-readable-accent)!important}';document.head.append(style);requestAnimationFrame(sync);})();"""
# Remove competing periodic writers from the settings patch output.
s=s.replace('setInterval(applyTheme,500);','').replace('setInterval(colors,300)','')
i=s.rfind('</script>')
assert i>=0
s=s[:i]+js+s[i:]
p.write_text(s)
