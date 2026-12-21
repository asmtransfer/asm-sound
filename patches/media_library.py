import pathlib
root=next(pathlib.Path('source').glob('**/app/src/main'))
p=root/'AndroidManifest.xml'
s=p.read_text().replace('<application','<uses-permission android:name="android.permission.READ_MEDIA_AUDIO"/><uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE" android:maxSdkVersion="32"/><application',1)
p.write_text(s)
p=next(root.rglob('MainActivity.java'))
s=p.read_text().replace('setupMedia(); web.addJavascriptInterface','web.addJavascriptInterface(new LibraryBridge(),"AsmLibrary"); setupMedia(); web.addJavascriptInterface')
pos=s.rfind('}')
s=s[:pos]+'''
 private String audioPermission(){return android.os.Build.VERSION.SDK_INT>=33?"android.permission.READ_MEDIA_AUDIO":"android.permission.READ_EXTERNAL_STORAGE";}
 private class LibraryBridge {
 @JavascriptInterface public void scan(){runOnUiThread(()->{if(android.os.Build.VERSION.SDK_INT>=23 && checkSelfPermission(audioPermission())!=android.content.pm.PackageManager.PERMISSION_GRANTED){requestPermissions(new String[]{audioPermission()},77);}else scanMusic();});}
 }
 @Override public void onRequestPermissionsResult(int r,String[] p,int[] g){super.onRequestPermissionsResult(r,p,g);if(r==77&&g.length>0&&g[0]==0)scanMusic();}
 private void scanMusic(){new Thread(()->{
 org.json.JSONArray rows=new org.json.JSONArray();
 android.net.Uri base=android.provider.MediaStore.Audio.Media.EXTERNAL_CONTENT_URI;
 String[] cols={"_id","_display_name","_size","date_modified","artist","album","duration"};
 try(android.database.Cursor c=getContentResolver().query(base,cols,"is_music=1 AND duration>=30000",null,"_display_name ASC")){
 if(c!=null)while(c.moveToNext()){String name=c.getString(1);if(name==null)continue;org.json.JSONObject o=new org.json.JSONObject();o.put("name",name);o.put("size",c.getLong(2));o.put("lastModified",c.getLong(3)*1000);o.put("artist",c.getString(4));o.put("album",c.getString(5));o.put("nativeUrl","https://app.asmsound.local/music/"+c.getLong(0));rows.put(o);}
 }catch(Exception e){android.util.Log.e("ASM","Scan failed",e);}
 command("window.asmScanned("+rows.toString()+")");
 }).start();}
'''+s[pos:]
needle='if(r.getUrl().toString().equals("https://app.asmsound.local/index.html"))'
s=s.replace(needle,'''if(r.getUrl().toString().startsWith("https://app.asmsound.local/music/")){try{long id=Long.parseLong(r.getUrl().getLastPathSegment());android.net.Uri u=android.content.ContentUris.withAppendedId(android.provider.MediaStore.Audio.Media.EXTERNAL_CONTENT_URI,id);String mime=getContentResolver().getType(u);return new WebResourceResponse(mime==null?"audio/mpeg":mime,null,getContentResolver().openInputStream(u));}catch(Exception e){return new WebResourceResponse("text/plain","UTF-8",404,"Not Found",java.util.Collections.emptyMap(),new java.io.ByteArrayInputStream(new byte[0]));}} '''+needle)
p.write_text(s)
p=root/'assets/index.html'
s=p.read_text().replace('URL.createObjectURL(tracks[idx])','trackUrl(tracks[idx])').replace('URL.createObjectURL(tracks[prepared])','trackUrl(tracks[prepared])')
i=s.rfind('</script>')
s=s[:i]+'''
;function trackUrl(f){return f.nativeUrl||URL.createObjectURL(f)}
window.asmScanned=function(rows){const saved=JSON.parse(localStorage.getItem('asmLastTrack')||'null');for(const f of rows){if(!tracks.some(t=>t.name===f.name&&t.size===f.size))tracks.push(f)}$('library').textContent='Медиатека ('+tracks.length+')';if(idx<0&&tracks.length){const n=tracks.findIndex(f=>trackKey(f)===saved?.key);load(n<0?0:n,false);if(n>=0)a.addEventListener('loadedmetadata',()=>{a.currentTime=Math.min(saved.time||0,a.duration||0)},{once:true})}if(!$('list').hidden)renderLibrary();$('status').textContent='Найдено музыки: '+rows.length};
const originalRender=renderLibrary;renderLibrary=function(){originalRender();const b=document.createElement('button');b.textContent='Сканировать музыку телефона';b.onclick=()=>AsmLibrary.scan();$('list').prepend(b)};
setTimeout(()=>{if(window.AsmLibrary)AsmLibrary.scan()},1500);
'''+s[i:]
p.write_text(s)
