import pathlib,re
root=next(pathlib.Path('source').glob('**/app/src/main'))
p=next(root.rglob('MainActivity.java'))
s=p.read_text()
pkg=re.search(r'package\s+([\w.]+);',s).group(1)
service=p.parent/'PlaybackKeepAlive.java'
service.write_text('package '+pkg+''';
public class PlaybackKeepAlive extends android.app.Service {
 private android.os.PowerManager.WakeLock lock;
 @Override public android.os.IBinder onBind(android.content.Intent i){return null;}
 @Override public int onStartCommand(android.content.Intent i,int flags,int id){
 android.app.NotificationManager nm=getSystemService(android.app.NotificationManager.class);
 if(android.os.Build.VERSION.SDK_INT>=26)nm.createNotificationChannel(new android.app.NotificationChannel("asm_background","ASM SOUND — воспроизведение",android.app.NotificationManager.IMPORTANCE_LOW));
 android.app.Notification.Builder b=android.os.Build.VERSION.SDK_INT>=26?new android.app.Notification.Builder(this,"asm_background"):new android.app.Notification.Builder(this);
 android.app.PendingIntent open=android.app.PendingIntent.getActivity(this,0,new android.content.Intent(this,MainActivity.class),android.app.PendingIntent.FLAG_IMMUTABLE|android.app.PendingIntent.FLAG_UPDATE_CURRENT);
 startForeground(102,b.setSmallIcon(android.R.drawable.ic_media_play).setContentTitle("ASM SOUND").setContentText("Фоновое воспроизведение").setContentIntent(open).setOngoing(true).build());
 if(lock==null){lock=((android.os.PowerManager)getSystemService(POWER_SERVICE)).newWakeLock(android.os.PowerManager.PARTIAL_WAKE_LOCK,"ASM:Playback");lock.setReferenceCounted(false);}
 if(!lock.isHeld())lock.acquire();
 return START_NOT_STICKY;
 }
 @Override public void onDestroy(){if(lock!=null&&lock.isHeld())lock.release();super.onDestroy();}
}
''')
needle='if(title.isEmpty())return;'
assert needle in s
s=s.replace(needle,needle+'''
 if(playing&&!asmKeeping){try{Intent keep=new Intent(MainActivity.this,PlaybackKeepAlive.class);if(android.os.Build.VERSION.SDK_INT>=26)startForegroundService(keep);else startService(keep);asmKeeping=true;}catch(Exception e){android.util.Log.w("ASM","Background service unavailable",e);}}
 if(playing){asmHandler.removeCallbacks(asmStop); }else if(asmKeeping){asmHandler.removeCallbacks(asmStop);asmHandler.postDelayed(asmStop,15000);}
''')
pos=s.rfind('}')
s=s[:pos]+'''
 private boolean asmKeeping=false;
 private final android.os.Handler asmHandler=new android.os.Handler(android.os.Looper.getMainLooper());
 private final Runnable asmStop=()->{stopService(new Intent(this,PlaybackKeepAlive.class));asmKeeping=false;};
'''+s[pos:]
s=s.replace('if(session!=null)session.release();','asmHandler.removeCallbacks(asmStop);asmStop.run();if(session!=null)session.release();')
p.write_text(s)
p=root/'AndroidManifest.xml'
s=p.read_text()
s=s.replace('<application','<uses-permission android:name="android.permission.FOREGROUND_SERVICE"/><uses-permission android:name="android.permission.FOREGROUND_SERVICE_MEDIA_PLAYBACK"/><uses-permission android:name="android.permission.WAKE_LOCK"/><application',1)
s=s.replace('</application>','<service android:name=".PlaybackKeepAlive" android:exported="false" android:foregroundServiceType="mediaPlayback"/></application>')
p.write_text(s)
