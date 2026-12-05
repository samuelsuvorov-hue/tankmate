# shrink a Sketchfab tank .glb into a chess piece: one mesh per material, simplified, base colour textures only (JPEG),
# centred on x/z, base at y 0, longest side 1 unit.   usage: piecepack.py in.glb out.glb target_tris texsize [skip-material-substrings]
import sys,io,json,struct,os,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'../../panther/tools'));from glbio import load
from PIL import Image
src,out,target,texsz=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);skip=sys.argv[5].split(',') if len(sys.argv)>5 and sys.argv[5] else []
J,b,bin0,P=load(src);MATS=J.get('materials',[])
def mname(i):return MATS[i].get('name','') if i is not None and i<len(MATS) else ''
P=[p for p in P if not any(s and s.lower() in (mname(p['mat'])+' '+p['name']).lower() for s in skip)]
allp=np.vstack([p['pos'] for p in P]);mn=allp.min(0);mx=allp.max(0);size=mx-mn;L=max(size[0],size[2])
C=np.array([(mn[0]+mx[0])/2,mn[1],(mn[2]+mx[2])/2])
import meshoptimizer as mo
def weld(pos,nor,uv,idx):
    # merge corners that share a position and texture spot, ignoring normals (many exports split every triangle,
    # which stops simplification); normals are rebuilt afterwards
    key=np.c_[np.round(pos,5),np.round(uv,4)];_,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
    return pos[first],nor[first],uv[first],inv[idx]
def autosmooth(pos,uv,idx,deg=40):
    # per-corner normals: average the faces round a vertex that bend less than deg from this one (hard edges stay sharp)
    P=pos[idx];fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);fu=fn/(np.linalg.norm(fn,axis=1,keepdims=True)+1e-12)
    pk=np.unique(np.round(pos,5),axis=0,return_inverse=True)[1].ravel()   # same spot even across UV seams
    cv=pk[idx].ravel();cf=np.repeat(np.arange(len(idx)),3);order=np.argsort(cv,kind='stable');cs=np.cos(np.radians(deg))
    N=np.zeros((len(cv),3));starts=np.r_[0,np.flatnonzero(np.diff(cv[order]))+1,len(cv)]
    for a,b in zip(starts[:-1],starts[1:]):
        cs_=order[a:b];fs=cf[cs_];U=fu[fs];F=fn[fs];M=(U@U.T)>=cs;N[cs_]=M@F
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    # split corners into vertices by (vertex, normal)
    key=np.c_[idx.ravel(),np.round(N,2)];_,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True)
    vi=idx.ravel()[first];return pos[vi],N[first],uv[vi],inv.ravel().reshape(-1,3)
def simplify(W,err):
    # edge-collapse simplification (meshoptimizer) down to a shape error of err (share of the model's size):
    # keeps shapes and UV seams instead of welding nearby points together; parts smaller than err are dropped
    pos,nor,uv,idx=W
    flat=idx.astype(np.uint32).ravel();out=np.zeros_like(flat)
    n=mo.simplify(out,flat,pos.astype(np.float32),target_index_count=3,target_error=err,options=getattr(mo,'SIMPLIFY_PRUNE',0))
    t=out[:n].reshape(-1,3).astype(np.int64);used=np.unique(t);remap=-np.ones(len(pos),np.int64);remap[used]=np.arange(len(used))
    return autosmooth(pos[used],uv[used],remap[t])
# merge per material (normalised space)
KEEP=[k for k in os.environ.get('KEEP','').split(',') if k]
# PERPRIM="name:ratio,..." simplifies each part of that material on its own to that share of its triangles, never dropping it
# (a running gear of hundreds of dense wheels and links loses them all at once when they share one budget)
PP={k.split(':')[0]:float(k.split(':')[1]) for k in os.environ.get('PERPRIM','').split(',') if ':' in k}
def perprim(p,ratio):
    _,first,inv=np.unique(np.round(p['pos'],5),axis=0,return_index=True,return_inverse=True)   # weld by position only: texture seams would lock it
    pos,nor,uv,idx=p['pos'][first],p['nor'][first],p['uv'][first].astype(np.float64),inv.ravel()[p['idx']]
    flat=idx.astype(np.uint32).ravel();o=np.zeros_like(flat);tg=max(12,int(len(flat)*ratio)//3*3)
    n=mo.simplify(o,flat,pos.astype(np.float32),target_index_count=tg,target_error=1.)
    if n>tg*1.5:n=mo.simplify_sloppy(o,flat,pos.astype(np.float32),target_index_count=tg,target_error=1.)   # loose bolts and plates stall the careful one
    t=o[:n].reshape(-1,3).astype(np.int64);used=np.unique(t);rm=-np.ones(len(pos),np.int64);rm[used]=np.arange(len(used))
    return dict(p,pos=pos[used],nor=nor[used],uv=uv[used],idx=rm[t])
G={}
for p in P:
    keep=any(k and k==p['name'] for k in KEEP)   # parts kept at full detail (thin parts like gun barrels collapse when simplified)
    if mname(p['mat']) in PP:p=perprim(p,PP[mname(p['mat'])]);keep=True
    g=G.setdefault((p['mat'],keep),dict(pos=[],nor=[],uv=[],idx=[],n=0))
    g['pos'].append((p['pos']-C)/L);g['nor'].append(p['nor']);g['uv'].append(p['uv'].astype(np.float64));g['idx'].append(p['idx']+g['n']);g['n']+=len(p['pos'])
for g in G.values():
    for k in('pos','nor','uv','idx'):g[k]=np.vstack(g[k])
total=sum(len(g['idx']) for g in G.values())
WG={m:weld(g['pos'],g['nor'],g['uv'],g['idx']) for m,g in G.items()}
# MATERR="name:factor,..." scales the allowed shape error per material (e.g. keep a hull sharp while heavy track detail is cut harder)
MW={k.split(':')[0]:float(k.split(':')[1]) for k in os.environ.get('MATERR','').split(',') if ':' in k}
def run(e):R={m:(autosmooth(w[0],w[2],w[3]) if m[1] else simplify(w,e*MW.get(mname(m[0]),1))) for m,w in WG.items()};return R,sum(len(r[3]) for r in R.values())
# MATTGT="name:tris,..." gives each material its own triangle budget, searched separately (for models where one material has
# thousands of tiny parts that all vanish at once past some error, which drags a shared search off balance)
MT={k.split(':')[0]:int(k.split(':')[1]) for k in os.environ.get('MATTGT','').split(',') if ':' in k}
def search(w,tg):
    if len(w[3])<=tg:return autosmooth(w[0],w[2],w[3])
    lo,hi=1e-5,float(os.environ.get('MAXERR','.05'));best=None
    for _ in range(18):
        e=(lo*hi)**.5;r=simplify(w,e)
        if len(r[3])>tg:lo=e
        else:hi=e;best=r
    return best if best is not None else simplify(w,hi)
if MT:
    R={m:(autosmooth(w[0],w[2],w[3]) if m[1] else search(w,MT.get(mname(m[0]),target))) for m,w in WG.items()};n=sum(len(r[3]) for r in R.values())
    for m,r in R.items():print('  ',mname(m[0]),len(r[3]))
elif total<=target:R={m:autosmooth(w[0],w[2],w[3]) for m,w in WG.items()};n=total
else:
    lo,hi=1e-5,float(os.environ.get('MAXERR','.05'))
    for _ in range(16):
        e=(lo*hi)**.5;R,n=run(e)
        if n>target:lo=e
        else:hi=e
    R,n=run(hi);print('  shape error %.4f'%hi)
print(os.path.basename(src),'tris',total,'->',n,'size',np.round(size/L,3))
bufs=bytearray();views=[];accs=[];prims=[];mats=[];imgs=[];texs=[]
def view(arr,target=None):
    while len(bufs)%4:bufs.append(0)
    o=len(bufs);bufs.extend(arr.tobytes());v=dict(buffer=0,byteOffset=o,byteLength=len(arr.tobytes()))
    if target:v['target']=target
    views.append(v);return len(views)-1
def acc(arr,typ,ct=5126,target=34962):
    a=dict(bufferView=view(arr,target),componentType=ct,count=len(arr),type=typ)
    if typ=='VEC3'and ct==5126:a['min']=arr.min(0).tolist();a['max']=arr.max(0).tolist()
    accs.append(a);return len(accs)-1
texcache={}
def tex(ti):
    if ti in texcache:return texcache[ti]
    im=J['images'][J['textures'][ti]['source']];bv=J['bufferViews'][im['bufferView']];o=bin0+bv.get('byteOffset',0)
    I=Image.open(io.BytesIO(b[o:o+bv['byteLength']])).convert('RGB');I.thumbnail((texsz,texsz),Image.LANCZOS);f=io.BytesIO();I.save(f,'JPEG',quality=82)
    imgs.append(dict(bufferView=view(np.frombuffer(f.getvalue(),np.uint8)),mimeType='image/jpeg'));texs.append(dict(source=len(imgs)-1,sampler=0));texcache[ti]=len(texs)-1;return texcache[ti]
for (m,_kp),(pos,nor,uv,idx) in R.items():
    if not len(idx):continue
    M=MATS[m] if m is not None and m<len(MATS) else {};pbr=M.get('pbrMetallicRoughness',{});nm={'pbrMetallicRoughness':{'baseColorFactor':pbr.get('baseColorFactor',[1,1,1,1])[:3]+[1],'metallicFactor':0,'roughnessFactor':.75},'name':M.get('name','m%d'%len(mats)),'doubleSided':True}
    bc=pbr.get('baseColorTexture') or (M.get('extensions',{}).get('KHR_materials_pbrSpecularGlossiness',{}).get('diffuseTexture'))
    if bc is not None and 'textures' in J:nm['pbrMetallicRoughness']['baseColorTexture']={'index':tex(bc['index'])}
    else:uv=None
    mats.append(nm)
    at={'POSITION':acc(pos.astype(np.float32),'VEC3'),'NORMAL':acc(nor.astype(np.float32),'VEC3')}
    if uv is not None:at['TEXCOORD_0']=acc(uv.astype(np.float32),'VEC2')
    prims.append(dict(attributes=at,indices=acc(idx.astype(np.uint32).ravel(),'SCALAR',5125,34963),material=len(mats)-1))
OJ=dict(asset=dict(version='2.0',generator='piecepack',extras=J['asset'].get('extras',{})),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name='piece')],meshes=[dict(primitives=prims)],
        materials=mats,accessors=accs,bufferViews=views,buffers=[dict(byteLength=0)])
if imgs:OJ.update(images=imgs,textures=texs,samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)])
while len(bufs)%4:bufs.append(0)
OJ['buffers'][0]['byteLength']=len(bufs);js=json.dumps(OJ,separators=(',',':')).encode()
while len(js)%4:js+=b' '
tot=28+len(js)+len(bufs);open(out,'wb').write(struct.pack('<III',0x46546C67,2,tot)+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(bufs),0x004E4942)+bytes(bufs));print(' ->',out,tot)
