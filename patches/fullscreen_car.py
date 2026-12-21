import pathlib
root=next(pathlib.Path('source').glob('**/app/src/main'))
p=root/'assets/index.html'
s=p.read_text()
i=s.rfind('</script>')
assert i>=0
s=s[:i]+";(()=>{const logo=$('emblem');if(!logo)return;const stage=logo.parentElement;const css=document.createElement('style');css.textContent='body.asmFullCar #viz{position:fixed!important;inset:0!important;width:100vw!important;height:100vh!important;max-width:none!important;max-height:none!important;pointer-events:none!important;z-index:0!important}body.asmFullCar #emblem{position:relative!important;z-index:1!important}body.asmFullCar.asmHideLogo #emblem{visibility:hidden!important}body.asmFullCar .asmCarOverlay{display:flex!important}';document.head.append(css);const controls=document.createElement('div');controls.className='asmCarOverlay';controls.style.cssText='display:none;position:fixed;bottom: max(18px, env(safe-area-inset-bottom));left:50%;transform:translateX(-50%);z-index:2147483647;gap:8px;align-items:center;background:#111e;border:1px solid #b88b38;border-radius:16px;padding:8px;max-width:95vw;transition:opacity .2s';let timer;function reveal(){controls.style.opacity='1';controls.style.pointerEvents='auto';clearTimeout(timer);timer=setTimeout(()=>{controls.style.opacity='0';controls.style.pointerEvents='none'},5000)}function button(t,fn){const b=document.createElement('button');b.textContent=t;b.style.cssText='width:auto!important;min-width:44px;padding:12px!important;background:#222;color:#e8b94f;border:1px solid #555;border-radius:10px';b.onclick=e=>{e.stopPropagation();fn();reveal()};controls.append(b)}button('⏮',()=>$('prev').click());button('⏯',()=>a.paused?play():(cancelFade(),a.pause()));button('⏭',()=>$('next').click());button('ASM',()=>{document.body.classList.toggle('asmHideLogo');localStorage.setItem('asmHideLogo',document.body.classList.contains('asmHideLogo')?'1':'0')});document.body.append(controls);document.body.classList.toggle('asmHideLogo',localStorage.getItem('asmHideLogo')==='1');let active=false;function sync(){const on=!!carMode;if(on===active)return;active=on;document.body.classList.toggle('asmFullCar',on);try{AsmNative.fullscreen(on)}catch{}if(on)reveal();else clearTimeout(timer);window.dispatchEvent(new Event('resize'))}setInterval(sync,150);document.addEventListener('click',e=>{if(active&&!controls.contains(e.target))reveal()},true);})();"+s[i:]
p.write_text(s)
p=next(root.rglob('MainActivity.java'))
s=p.read_text()
needle='private class MediaBridge {'
assert needle in s
s=s.replace(needle,needle+'''
 @JavascriptInterface public void fullscreen(boolean enabled){runOnUiThread(()->{getWindow().getDecorView().setSystemUiVisibility(enabled?5894:0);if(enabled)getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);else getWindow().clearFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);});}
''')
p.write_text(s)
