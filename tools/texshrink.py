# shrink every texture in a .glb (keeps PNG so alpha survives) and drop normal maps.   usage: texshrink.py in.glb out.glb size
import sys,io,json,struct
from PIL import Image
src,out,size=sys.argv[1],sys.argv[2],int(sys.argv[3])
d=open(src,'rb').read();n=struct.unpack('<I',d[12:16])[0];J=json.loads(d[20:20+n]);o=20+n;bn=struct.unpack('<I',d[o:o+4])[0];B=d[o+8:o+8+bn]
for m in J.get('materials',[]):m.pop('normalTexture',None);m.pop('occlusionTexture',None);m.get('pbrMetallicRoughness',{}).pop('metallicRoughnessTexture',None)
used={m['pbrMetallicRoughness']['baseColorTexture']['index'] for m in J['materials'] if 'baseColorTexture' in m.get('pbrMetallicRoughness',{})}
used_img={J['textures'][t]['source'] for t in used}
views=J['bufferViews'];blobs=[]
for i,v in enumerate(views):blobs.append(B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']])
for ii,im in enumerate(J['images']):
    bv=im['bufferView']
    if ii in used_img:
        I=Image.open(io.BytesIO(blobs[bv]));I.thumbnail((size,size));s=io.BytesIO();I.save(s,'PNG',optimize=True);blobs[bv]=s.getvalue()
    else:blobs[bv]=b''
nb=bytearray()
for v,b in zip(views,blobs):
    while len(nb)%4:nb.append(0)
    v['byteOffset']=len(nb);v['byteLength']=len(b);nb+=b
while len(nb)%4:nb.append(0)
J['buffers'][0]['byteLength']=len(nb)
js=json.dumps(J).encode();js+=b' '*((4-len(js)%4)%4)
open(out,'wb').write(struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(nb))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(nb),0x004E4942)+bytes(nb))
print(out,12+16+len(js)+len(nb))
