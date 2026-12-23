import pathlib
p=next(pathlib.Path('source').glob('**/MainActivity.java'))
s=p.read_text()
old='return new WebResourceResponse(mime==null?"audio/mpeg":mime,null,getContentResolver().openInputStream(u));'
assert old in s
s=s.replace(old,'return asmAudioResponse(r,u,mime);')
i=s.rfind('}')
s=s[:i]+'''
 private WebResourceResponse asmAudioResponse(android.webkit.WebResourceRequest r,android.net.Uri u,String mime) throws java.io.IOException {
  String type=mime==null?"audio/mpeg":mime;
  long size=-1;
  try(android.database.Cursor cur=getContentResolver().query(u,new String[]{"_size"},null,null,null)){if(cur!=null&&cur.moveToFirst())size=cur.getLong(0);}
  java.util.Map<String,String> headers=new java.util.HashMap<>();
  String range=null;
  for(java.util.Map.Entry<String,String> e:r.getRequestHeaders().entrySet())if(e.getKey().equalsIgnoreCase("Range"))range=e.getValue();
  if(size>0){headers.put("Accept-Ranges","bytes");headers.put("Cache-Control","no-store");headers.put("Content-Length",Long.toString(size));}
  if(size>0&&range!=null&&range.matches("bytes=[0-9]*-[0-9]*")){
   String[] parts=range.substring(6).split("-", -1);
   long start=parts[0].isEmpty()?Math.max(0,size-Long.parseLong(parts[1])):Long.parseLong(parts[0]);
   long end=parts[0].isEmpty()||parts[1].isEmpty()?size-1:Math.min(size-1,Long.parseLong(parts[1]));
   if(start>=size||end<start){headers.put("Content-Range","bytes */"+size);headers.put("Content-Length","0");return new WebResourceResponse(type,null,416,"Range Not Satisfiable",headers,new java.io.ByteArrayInputStream(new byte[0]));}
   java.io.InputStream in=getContentResolver().openInputStream(u);
   if(in==null)throw new java.io.IOException("Audio unavailable");
   try{long left=start;while(left>0){long n=in.skip(left);if(n<=0){if(in.read()<0)throw new java.io.EOFException();n=1;}left-=n;}}catch(java.io.IOException e){in.close();throw e;}
   final long length=end-start+1;
   java.io.InputStream bounded=new java.io.FilterInputStream(in){
    long remaining=length;
    @Override public int read() throws java.io.IOException {if(remaining<=0)return -1;int v=super.read();if(v>=0)remaining--;return v;}
    @Override public int read(byte[] b,int off,int len) throws java.io.IOException {if(len==0)return 0;if(remaining<=0)return -1;int n=super.read(b,off,(int)Math.min(len,remaining));if(n>0)remaining-=n;return n;}
    @Override public long skip(long n) throws java.io.IOException {long k=super.skip(Math.min(n,remaining));remaining-=k;return k;}
    @Override public int available() throws java.io.IOException {return (int)Math.min(remaining,super.available());}
   };
   headers.put("Content-Range","bytes "+start+"-"+end+"/"+size);headers.put("Content-Length",Long.toString(length));
   return new WebResourceResponse(type,null,206,"Partial Content",headers,bounded);
  }
  return new WebResourceResponse(type,null,200,"OK",headers,getContentResolver().openInputStream(u));
 }
'''+s[i:]
p.write_text(s)
