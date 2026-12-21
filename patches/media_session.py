import pathlib
root=next(pathlib.Path('source').glob('**/app/src/main'))
p=next(root.rglob('MainActivity.java'))
s=p.read_text().replace('private WebView web;', 'private android.media.session.MediaSession session; private WebView web;')
s=s.replace('web.loadUrl("https://app.asmsound.local/index.html");','setupMedia(); web.addJavascriptInterface(new MediaBridge(),"AsmNative"); web.loadUrl("https://app.asmsound.local/index.html");')
pos=s.rfind('}')
s=s[:pos]+'''
 private void command(String js){runOnUiThread(()->web.evaluateJavascript(js,null));}
 private void setupMedia(){
 session=new android.media.session.MediaSession(this,"ASM SOUND");
 session.setFlags(3);
 session.setCallback(new android.media.session.MediaSession.Callback(){
 public void onPlay(){command("play()");}
 public void onPause(){command("cancelFade();a.pause()");}
 public void onSkipToNext(){command("document.getElementById('next').click()");}
 public void onSkipToPrevious(){command("document.getElementById('prev').click()");}
 public void onSeekTo(long ms){command("a.currentTime="+(ms/1000.0));}
 });
 android.app.NotificationManager nm=getSystemService(android.app.NotificationManager.class);
 if(android.os.Build.VERSION.SDK_INT>=26)nm.createNotificationChannel(new android.app.NotificationChannel("asm_music","ASM SOUND",android.app.NotificationManager.IMPORTANCE_LOW));
 }
 private class MediaBridge {
 @JavascriptInterface public void update(String title,boolean playing,long position,long duration){
 runOnUiThread(()->{
 if(title.isEmpty())return;
 session.setActive(true);
 session.setMetadata(new android.media.MediaMetadata.Builder().putString(android.media.MediaMetadata.METADATA_KEY_TITLE,title).putString(android.media.MediaMetadata.METADATA_KEY_ARTIST,"ASM SOUND").putLong(android.media.MediaMetadata.METADATA_KEY_DURATION,duration).build());
 session.setPlaybackState(new android.media.session.PlaybackState.Builder().setActions(2|4|16|32|256|512).setState(playing?3:2,position,playing?1f:0f).build());
 android.app.PendingIntent open=android.app.PendingIntent.getActivity(MainActivity.this,0,new Intent(MainActivity.this,MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP),android.app.PendingIntent.FLAG_IMMUTABLE|android.app.PendingIntent.FLAG_UPDATE_CURRENT);
 android.app.Notification.Builder b=android.os.Build.VERSION.SDK_INT>=26?new android.app.Notification.Builder(MainActivity.this,"asm_music"):new android.app.Notification.Builder(MainActivity.this);
 b.setSmallIcon(android.R.drawable.ic_media_play).setContentTitle(title).setContentText("ASM SOUND").setContentIntent(open).setVisibility(android.app.Notification.VISIBILITY_PUBLIC).setOnlyAlertOnce(true).setOngoing(playing).setStyle(new android.app.Notification.MediaStyle().setMediaSession(session.getSessionToken()).setShowActionsInCompactView(0,1,2));
 b.addAction(android.R.drawable.ic_media_previous,"Previous",mediaAction("prev",1));b.addAction(playing?android.R.drawable.ic_media_pause:android.R.drawable.ic_media_play,playing?"Pause":"Play",mediaAction(playing?"pause":"play",2));b.addAction(android.R.drawable.ic_media_next,"Next",mediaAction("next",3));
 getSystemService(android.app.NotificationManager.class).notify(101,b.build());
 });
 }
 }
 private android.app.PendingIntent mediaAction(String action,int id){return android.app.PendingIntent.getActivity(this,id,new Intent(this,MainActivity.class).setAction("asm."+action).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP),android.app.PendingIntent.FLAG_UPDATE_CURRENT|android.app.PendingIntent.FLAG_IMMUTABLE);}
 @Override protected void onNewIntent(Intent i){super.onNewIntent(i);String x=i.getAction();if("asm.play".equals(x))command("play()");else if("asm.pause".equals(x))command("cancelFade();a.pause()");else if("asm.next".equals(x))command("document.getElementById('next').click()");else if("asm.prev".equals(x))command("document.getElementById('prev').click()");}
 @Override protected void onDestroy(){if(session!=null)session.release();getSystemService(android.app.NotificationManager.class).cancel(101);super.onDestroy();}
'''+s[pos:]
p.write_text(s)
p=root/'assets/index.html'
s=p.read_text()
i=s.rfind('</script>')
assert i>=0
s=s[:i]+'''
;(()=>{let last='';function sync(){try{if(idx<0||!window.AsmNative)return;const title=$('title').textContent,playing=!a.paused&&!a.ended,key=title+'|'+playing+'|'+Math.floor(a.currentTime/5);if(key===last)return;last=key;AsmNative.update(title,playing,Math.round((a.currentTime||0)*1000),Number.isFinite(a.duration)?Math.round(a.duration*1000):0)}catch(e){}}setInterval(sync,500);document.addEventListener('visibilitychange',sync);for(const ev of ['play','pause','loadedmetadata','seeked','ended'])document.addEventListener(ev,sync,true)})();
'''+s[i:]
p.write_text(s)
