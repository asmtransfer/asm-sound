import pathlib
p=next(pathlib.Path('source').glob('**/app/src/main/assets/index.html'))
s=p.read_text()
needle='return f.nativeUrl||URL.createObjectURL(f)'
assert needle in s
s=s.replace(needle,'return f.asmBlob?URL.createObjectURL(f.asmBlob):f.nativeUrl||URL.createObjectURL(f)')
i=s.rfind('</script>')
js=""";(()=>{let generation=0;const original=load;const cache=new Map();const cfControl=document.getElementById('crossfade')||cf;cfControl.value='0';cfControl.disabled=true;const note=document.createElement('div');note.textContent='Crossfade временно отключён для проверки стабильности';cfControl.insertAdjacentElement('afterend',note);async function read(f){if(cache.has(f.nativeUrl))return cache.get(f.nativeUrl);const response=await fetch(f.nativeUrl,{cache:'no-store'});if(!response.ok)throw Error('HTTP '+response.status);const blob=await response.blob();if(f.size>0&&blob.size!==f.size)throw Error('Incomplete audio: '+blob.size+'/'+f.size);cache.clear();cache.set(f.nativeUrl,blob);return blob}load=async function(i,autoplay=true){if(!tracks.length)return;const token=++generation;const n=(i+tracks.length)%tracks.length,f=tracks[n];if(!f.nativeUrl)return original(i,autoplay);cancelFade();a.pause();$('status').textContent='Загрузка локального аудио…';try{const blob=await read(f);if(token!==generation)return;for(const t of tracks)if(t!==f)delete t.asmBlob;f.asmBlob=blob;return original(i,autoplay)}catch(e){if(token!==generation)return;$('status').textContent='Ошибка чтения файла: '+e.message;try{const rows=JSON.parse(localStorage.getItem('asmPlaybackDiagnostics')||'[]');rows.push({at:new Date().toISOString(),reason:String(e),track:f.name});localStorage.setItem('asmPlaybackDiagnostics',JSON.stringify(rows.slice(-30)))}catch{}}};})();
"""
s=s[:i]+js+s[i:]
p.write_text(s)
