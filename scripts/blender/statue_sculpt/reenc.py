"""nén lại ảnh trong tượng .glb (WebP) để đủ ngân sách 450 KB mỗi khối"""
import json,struct,sys,io,os
from PIL import Image
for src,dst in zip(sys.argv[1::2],sys.argv[2::2]):
    b=open(src,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+n]); bn=b[20+n+8:]; img={im['bufferView']:im for im in g.get('images',[])}; out=bytearray(); sz=[]
    for i,v in enumerate(g['bufferViews']):
        d=bn[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
        if i in img: p=Image.open(io.BytesIO(d)).convert('RGB'); nm=img[i]['name'].endswith('_n'); lim=int(os.environ.get('NPX' if nm else 'CPX',4096 if nm else 512)); p=p if p.width<=lim else p.resize((lim,lim),Image.LANCZOS); q=io.BytesIO(); p.save(q,'WEBP',quality=int(os.environ.get('QN' if nm else 'Q',os.environ.get('Q',82))),method=6); sz.append((len(d)//1024,len(q.getvalue())//1024)); d=q.getvalue()
        while len(out)%4: out.append(0)
        v['byteOffset']=len(out); v['byteLength']=len(d); out+=d
    while len(out)%4: out.append(0)
    g['buffers']=[{'byteLength':len(out)}]; j=json.dumps(g,separators=(',',':')).encode(); j+=b' '*(-len(j)%4)
    open(dst,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(out))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(out),b'BIN\0')+bytes(out)); print(dst.split('/')[-1],sz)
