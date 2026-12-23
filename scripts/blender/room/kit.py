"""kit.py — bo cong cu dung hinh dung chung cho can phong (build_room.py) va do bay tren ban (do_ban.py)."""
import os
REPO=os.path.abspath(__file__)
for _ in range(4): REPO=os.path.dirname(REPO)
REPO=REPO.replace('\\','/'); WORK=os.environ.get('ROOM_WORK',REPO+'/art/tmp_tex/room_work'); os.makedirs(WORK,exist_ok=True)
import bpy,bmesh,math,random,sys
from mathutils import Vector,Matrix
sys.path[:0]=[REPO+'/scripts/blender/room',REPO+'/scripts/textures',REPO+'/scripts/wheel']
T=WORK+'/'; ATLAS=os.environ.get('ROOM_ATLAS','do_vat.png')
bpy.ops.wm.read_factory_settings(use_empty=True)
R=random.Random(7); HX=HY=3.5; H=4.3; OBJ=[]; TT=.75
MATS={}
def mat(n,color=(1,1,1),tex=None,emit=0,vc=False,rough=.6,tex2=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough
    c=None
    if tex:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(tex); u=nt.nodes.new('ShaderNodeUVMap'); u.uv_map='UVMap'; nt.links.new(u.outputs[0],t.inputs[0]); mx=nt.nodes.new('ShaderNodeVectorMath'); mx.operation='MULTIPLY'; nt.links.new(t.outputs[0],mx.inputs[0]); mx.inputs[1].default_value=color; c=mx.outputs[0]
    elif vc:
        a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; c=a.outputs[0]
        if tex2:   # do vat: mau dinh nhan voi tam ghep hoa van
            t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(tex2); u=nt.nodes.new('ShaderNodeUVMap'); u.uv_map='UVMap'; nt.links.new(u.outputs[0],t.inputs[0]); mx=nt.nodes.new('ShaderNodeVectorMath'); mx.operation='MULTIPLY'; nt.links.new(t.outputs[0],mx.inputs[0]); nt.links.new(c,mx.inputs[1]); c=mx.outputs[0]
    if c: nt.links.new(c,b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value=(*color,1)
    if emit:
        e=nt.nodes.new('ShaderNodeEmission'); e.name='EM'; e.inputs[1].default_value=emit
        if c: nt.links.new(c,e.inputs[0])
        else: e.inputs[0].default_value=(*color,1)
        nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs[0])
    MATS[n]=m; return m
def lin(h):
    f=lambda v:(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4); return tuple(f(int(h[i:i+2],16)/255) for i in(1,3,5))
mat('PH_GACH',tex=T+'gach_mau.png'); mat('PH_GO',(.62,.40,.30),T+'go_min_mau.png'); mat('PH_GO_DAM',(.30,.17,.13),T+'go_min_mau.png')
mat('PH_VUA',lin('#e6c98c'),T+'vua_mau.png'); mat('PH_TRAN',lin('#efe6d0'),T+'vua_mau.png'); mat('PH_MAU',vc=True,tex2=T+ATLAS); mat('PH_TRANH',tex=WORK+'/tranh.png')
mat('PH_NGOAI',tex=WORK+'/ngoai.png',emit=3.2); mat('PH_DEN',vc=True,emit=.6)
# do vat: alpha cua mau dinh giu do nham va tinh kim loai: 0..0.5 = kim loai (nham=2a), 0.5..1 = phi kim (nham=2a-1)
MEN,VAI,DONG_B,GO_SON,LA=.5+.5*.16,.5+.5*.82,.5*.34,.5+.5*.46,.5+.5*.50
AW,AH=2048.,1024.; WHITE=(1700/AW,1-930/AH)
SC={'PH_GACH':.8,'PH_GO':.8,'PH_GO_DAM':.8,'PH_VUA':1.6,'PH_TRAN':1.6}
def add(me,m,col=None,mw=None,smooth=False,uv=None,grain=None,rm=.5+.5*.55):
    o=bpy.data.objects.new(me.name,me); bpy.context.collection.objects.link(o); 
    if mw is not None: me.transform(mw)
    me.materials.clear(); me.materials.append(MATS[m])
    if smooth: me.shade_smooth()
    ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); c=(*(col or (1,1,1)),rm if m=='PH_MAU' else 1); ca.data.foreach_set('color',list(c)*len(me.loops))
    if m=='PH_MAU' and uv is None:
        l=me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]; l.name='UVMap'; l.data.foreach_set('uv',list(WHITE)*len(me.loops))
    elif uv is None or not me.uv_layers:
        l=me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]; l.name='UVMap'; s=SC.get(m,1)
        bb=[Vector(v.co) for v in me.vertices]; mn=Vector(map(min,*[tuple(v) for v in bb])); mx=Vector(map(max,*[tuple(v) for v in bb])); d=mx-mn
        ax=grain if grain is not None else max(range(3),key=lambda i:d[i]); ox,oy=R.random(),R.random()
        if m=='PH_GACH': ox=oy=0
        for p in me.polygons:
            n=p.normal; k=max(range(3),key=lambda i:abs(n[i])); a,b=[i for i in range(3) if i!=k]
            if b==ax: a,b=b,a
            for li in p.loop_indices:
                v=me.vertices[me.loops[li].vertex_index].co; l.data[li].uv=(v[a]/s+ox,v[b]/s+oy)
    else: me.uv_layers[0].name='UVMap'
    OBJ.append(o); return o
def box(x,y,z,sx,sy,sz,m,col=None,bev=0,rot=None,div=1,**k):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
    if div>1:   # chia doc canh dai nhat de anh sang nuong theo dinh chuyen muot
        S=(sx,sy,sz); a=S.index(max(S)); no=Vector([i==a for i in range(3)])
        for i in range(1,div): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=no*S[a]*(i/div-.5),plane_no=no)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=1,affect='EDGES')
    me=bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); M=Matrix.Translation((x,y,z))
    if rot is not None: M=M@rot
    if rot is None: return add(me,m,col,M,**k)
    me.transform(rot.to_4x4()); me.transform(Matrix.Translation((x,y,z))); return add(me,m,col,None,**k)
def lathe(x,y,z,prof,m,col=None,seg=16,mw=None,cols=None,rm=.5+.5*.55):
    bm=bmesh.new(); L=[]
    for r,h in prof: L.append([bm.verts.new((r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),h)) for i in range(seg)] if r>1e-5 else [bm.verts.new((0,0,h))])
    fc=[]
    for j,(a,b) in enumerate(zip(L,L[1:])):
        for i in range(seg):
            i2=(i+1)%seg
            if len(a)>1 and len(b)>1: f=(a[i],a[i2],b[i2],b[i])
            elif len(a)>1: f=(a[i],a[i2],b[0])
            elif len(b)>1: f=(a[0],b[i2],b[i])
            else: continue
            bm.faces.new(f); fc.append(j)
    me=bpy.data.meshes.new('l'); bm.to_mesh(me); bm.free(); o=add(me,m,col,(Matrix.Translation((x,y,z))@(mw or Matrix())),smooth=True,rm=rm)
    if cols:
        ca=me.color_attributes['Col']
        for p,j in zip(me.polygons,fc):
            for li in p.loop_indices: ca.data[li].color=(*cols[min(j,len(cols)-1)],rm)
    return o
def cong(P,n):
    """Catmull-Rom qua cac diem (r,h), lay n diem cach deu theo do dai"""
    Q=[P[0]]+list(P)+[P[-1]]; D=[]
    for a,b,c,d in zip(Q,Q[1:],Q[2:],Q[3:]):
        for i in range(12):
            t=i/12; D.append(tuple(.5*(2*b[k]+(c[k]-a[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(-a[k]+3*b[k]-3*c[k]+d[k])*t**3) for k in(0,1)))
    D.append(P[-1]); L=[0]
    for a,b in zip(D,D[1:]): L.append(L[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    out=[]; j=0
    for i in range(n):
        s=L[-1]*i/(n-1)
        while j<len(L)-2 and L[j+1]<s: j+=1
        t=(s-L[j])/max(1e-9,L[j+1]-L[j]); out.append((max(0,D[j][0]+(D[j+1][0]-D[j][0])*t),D[j][1]+(D[j+1][1]-D[j][1])*t,i/(n-1)))
    return out
def gom(x,y,z,prof,uvb=None,col=(1,1,1),rm=MEN,seg=20,n=13,mw=None,shade=None,smooth=1,rep_u=1,ph=0):
    """vat tron xoay muot, trai hoa van theo o uvb=(x0,y0,x1,y1) px cua tam ghep; prof tu day len mieng"""
    P=cong(prof,n) if smooth else [(r,h,i/(len(prof)-1)) for i,(r,h) in enumerate(prof)]; V=[];F=[];U=[]; m=len(P)
    for r,h,t in P:
        for i in range(seg): a=2*math.pi*i/seg+ph; V.append((r*math.cos(a),r*math.sin(a),h))
    for j in range(m-1):
        for i in range(seg):
            q=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]; q=[(a,b) for a,b in q if not (P[a][0]<1e-5 and b==i+1)]
            F.append([a*seg+b%seg for a,b in q]); U+=[(P[a][2],b/seg) for a,b in q]
    me=bpy.data.meshes.new('g'); me.from_pydata(V,[],F); l=me.uv_layers.new(name='UVMap')
    for i,(t,u) in enumerate(U):
        if uvb: a=(u*rep_u); l.data[i].uv=((uvb[0]+.5+(uvb[2]-uvb[0]-1)*(a if a<=1 else a-1))/AW,1-(uvb[3]-(uvb[3]-uvb[1])*t)/AH)
        else: l.data[i].uv=WHITE
    o=add(me,'PH_MAU',col,Matrix.Translation((x,y,z))@(mw or Matrix()),smooth=True,uv=1,rm=rm)
    if shade:
        ca=me.color_attributes['Col']
        for lp in me.loops: c=shade(lp.vertex_index//seg/(m-1),lp.vertex_index%seg); ca.data[lp.index].color=(*c[:3],c[3] if len(c)>3 else rm)
    return o
def quad(P,m,uv=None,col=None):
    me=bpy.data.meshes.new('q'); me.from_pydata(P,[],[(0,1,2,3)]); l=me.uv_layers.new(name='UVMap')
    for i,u in enumerate(uv or [(0,0),(1,0),(1,1),(0,1)]): l.data[i].uv=u
    return add(me,m,col,None,uv=1)
def wall2d(outer,holes,th,m,M):
    """tuong phang (u,v) co lo, day th theo -w"""
    cu=bpy.data.curves.new('w','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=th/2
    for P in [outer]+holes:
        s=cu.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u=True
        for i,(u,v) in enumerate(P): s.points[i].co=(u,v,0,1)
    o=bpy.data.objects.new('w',cu); bpy.context.collection.objects.link(o); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
    for l in list(me.uv_layers): me.uv_layers.remove(l)
    me.transform(M@Matrix.Translation((0,0,-th/2))); return add(me,m)
KEM=lin('#f1e8d2'); XANH=lin('#2f5d4c'); DONG=lin('#b98a3c'); GOM=lin('#e9ece6'); LAM=lin('#2c4c86'); DAT=lin('#a4532f')
GIAY=lin('#e4d6b2')
def sach(M,w,h,d,k,day_=False):
    """mot cuon: gay cong phia truoc (y=0), hai bia, ruot giay lui 4 mm; goc toa do o canh trai duoi gay"""
    V=[];F=[];U=[];C=[]; x0=k*64.; nx=4; bl=.16*w; t=min(.0035,w*.14)
    def f(P,uv,c=(1,1,1)): n=len(V); V.extend(P); F.append(tuple(range(n,n+len(P)))); U.extend(uv); C.extend([c]*len(P))
    px=lambda a,b:((x0+a*64)/AW,1-(512+b*320)/AH); nen=px(.5,.09)
    arc=[(w*i/(nx-1),bl*(1-math.sin(math.pi*i/(nx-1))**.8) ) for i in range(nx)]
    for (a0,b0),(a1,b1) in zip(arc,arc[1:]):
        for z0,z1 in((0,1),): f([(a0,b0,h*z0),(a1,b1,h*z0),(a1,b1,h*z1),(a0,b0,h*z1)],[px(.02+.96*a0/w,.995-.99*z0),px(.02+.96*a1/w,.995-.99*z0),px(.02+.96*a1/w,.995-.99*z1),px(.02+.96*a0/w,.995-.99*z1)])
    for x,sg in((0,-1),(w,1)):
        P=[(x,bl,0),(x,d,0),(x,d,h),(x,bl,h)]; f(P if sg>0 else P[::-1],[nen]*4)
    f([(t,bl,h-.004),(w-t,bl,h-.004),(w-t,d-.004,h-.004),(t,d-.004,h-.004)],[WHITE]*4,GIAY)
    for a,b in((0,t),(w-t,w)): f([(a,bl,h),(b,bl,h),(b,d,h),(a,d,h)],[nen]*4)
    f([(p[0],p[1],h) for p in arc]+[(w,bl+.003,h),(0,bl+.003,h)],[nen]*(nx+2))
    if day_: f([(0,bl,0),(w,bl,0),(w,d,0),(0,d,0)][::-1],[nen]*4)
    me=bpy.data.meshes.new('s'); me.from_pydata(V,[],F); l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',[q for u in U for q in u]); o=add(me,'PH_MAU',None,M,uv=1,rm=VAI); ca=me.color_attributes['Col']; ca.data.foreach_set('color',[q for c in C for q in (*c,VAI)])
    for p in me.polygons[:nx-1]: p.use_smooth=True
