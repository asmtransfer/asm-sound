import pathlib
root=next(pathlib.Path('source').glob('**/app/src/main'))
p=root/'AndroidManifest.xml'
s=p.read_text().replace('<application','<uses-permission android:name="android.permission.BLUETOOTH" android:maxSdkVersion="30"/><uses-permission android:name="android.permission.BLUETOOTH_CONNECT"/><application',1)
p.write_text(s)
p=next(root.rglob('MainActivity.java'))
s=p.read_text().replace('setupMedia(); web.addJavascriptInterface','setupBluetooth(); web.addJavascriptInterface(new BluetoothBridge(),"AsmBluetooth"); setupMedia(); web.addJavascriptInterface',1)
s=s.replace('if(session!=null)session.release();','if(asmBtRegistered)unregisterReceiver(asmBtReceiver);if(session!=null)session.release();')
i=s.rfind('}')
s=s[:i]+'''
 private boolean asmBtRegistered=false;
 private String asmBtConnected="";
 private final android.os.Handler asmBtHandler=new android.os.Handler(android.os.Looper.getMainLooper());
 private android.content.SharedPreferences btPrefs(){return getSharedPreferences("asmBluetooth",0);}
 private final android.content.BroadcastReceiver asmBtReceiver=new android.content.BroadcastReceiver(){
 public void onReceive(android.content.Context c,Intent intent){
 try{
 android.bluetooth.BluetoothDevice d=intent.getParcelableExtra(android.bluetooth.BluetoothDevice.EXTRA_DEVICE);
 if(d==null||!btPrefs().getBoolean("enabled",false)||!d.getAddress().equals(btPrefs().getString("device","")))return;
 int state=intent.getIntExtra(android.bluetooth.BluetoothProfile.EXTRA_STATE,-1);
 if(state==android.bluetooth.BluetoothProfile.STATE_CONNECTED){asmBtConnected=d.getAddress();asmBtHandler.postDelayed(()->{if(asmBtConnected.equals(btPrefs().getString("device",""))&&btPrefs().getBoolean("enabled",false))command("window.asmBluetoothStart?.()");},2000);}
 else if(state==android.bluetooth.BluetoothProfile.STATE_DISCONNECTED){asmBtConnected="";command("window.asmBluetoothStop?.()");}
 }catch(Exception e){android.util.Log.w("ASM","Bluetooth event",e);}
 }};
 private void setupBluetooth(){android.content.IntentFilter f=new android.content.IntentFilter(android.bluetooth.BluetoothA2dp.ACTION_CONNECTION_STATE_CHANGED);if(android.os.Build.VERSION.SDK_INT>=33)registerReceiver(asmBtReceiver,f,android.content.Context.RECEIVER_EXPORTED);else registerReceiver(asmBtReceiver,f);asmBtRegistered=true;}
 private class BluetoothBridge{
 @JavascriptInterface public void devices(){runOnUiThread(()->{if(android.os.Build.VERSION.SDK_INT>=31&&checkSelfPermission("android.permission.BLUETOOTH_CONNECT")!=android.content.pm.PackageManager.PERMISSION_GRANTED){requestPermissions(new String[]{"android.permission.BLUETOOTH_CONNECT"},78);return;}try{org.json.JSONArray rows=new org.json.JSONArray();android.bluetooth.BluetoothAdapter adapter=android.bluetooth.BluetoothAdapter.getDefaultAdapter();if(adapter!=null)for(android.bluetooth.BluetoothDevice d:adapter.getBondedDevices()){org.json.JSONObject o=new org.json.JSONObject();o.put("name",d.getName());o.put("address",d.getAddress());rows.put(o);}command("window.asmBluetoothDevices("+rows.toString()+")");}catch(Exception e){command("window.asmBluetoothDevices([])");}});}
 @JavascriptInterface public void configure(boolean enabled,String address){btPrefs().edit().putBoolean("enabled",enabled).putString("device",address).apply();}
 }
'''+s[i:]
p.write_text(s)
p=root/'assets/index.html'
s=p.read_text()
i=s.rfind('</script>')
js=""";(()=>{const row=document.createElement('div');row.style.cssText='display:grid;gap:8px;margin:12px 0';const label=document.createElement('label'),check=document.createElement('input');check.type='checkbox';check.checked=localStorage.getItem('asmBtEnabled')==='true';label.append(check,document.createTextNode('Автовоспроизведение Bluetooth автомобиля'));const select=document.createElement('select');let address=localStorage.getItem('asmBtDevice')||'';select.add(new Option(localStorage.getItem('asmBtName')||'Выберите автомобиль',address));const refresh=document.createElement('button');refresh.textContent='Выбрать Bluetooth-устройство';refresh.onclick=()=>window.AsmBluetooth?.devices();window.asmBluetoothDevices=rows=>{select.replaceChildren(new Option('Выберите автомобиль',''));for(const d of rows)select.add(new Option(d.name||d.address,d.address));select.value=address};function save(){address=select.value;localStorage.setItem('asmBtDevice',address);localStorage.setItem('asmBtName',select.selectedOptions[0]?.textContent||'');localStorage.setItem('asmBtEnabled',String(check.checked));window.AsmBluetooth?.configure(check.checked,address)}check.onchange=select.onchange=save;row.append(label,select,refresh);$('preset').parentElement.append(row);window.asmBluetoothStart=()=>{if(idx>=0&&a.paused)play();else if(idx<0&&tracks.length)load(0)};window.asmBluetoothStop=()=>{cancelFade();a.pause()}})();"""
s=s[:i]+js+s[i:]
p.write_text(s)
