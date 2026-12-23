import os
REPO=os.path.abspath(__file__)
for _ in range(4): REPO=os.path.dirname(REPO)
REPO=REPO.replace('\\','/'); WORK=os.environ.get('ROOM_WORK',REPO+'/art/tmp_tex/room_work'); os.makedirs(WORK,exist_ok=True)
# Dung phong kieu Dong Duong quanh ban choi, uv0 = vat lieu lat, uv1 = lightmap. Don vi: met.
import bpy,bmesh,math,random,sys
from mathutils import Vector,Matrix
sys.path[:0]=[REPO+'/scripts/blender/room',REPO+'/scripts/textures',REPO+'/scripts/wheel']
T=WORK+'/'
bpy.ops.wm.read_factory_settings(use_empty=True)
R=random.Random(7); HX=HY=3.5; H=4.3; OBJ=[]; TT=.75
MATS={}
def mat(n,color=(1,1,1),tex=None,emit=0,vc=False,rough=.6):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough
    c=None
    if tex:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(tex); u=nt.nodes.new('ShaderNodeUVMap'); u.uv_map='UVMap'; nt.links.new(u.outputs[0],t.inputs[0]); mx=nt.nodes.new('ShaderNodeVectorMath'); mx.operation='MULTIPLY'; nt.links.new(t.outputs[0],mx.inputs[0]); mx.inputs[1].default_value=color; c=mx.outputs[0]
    elif vc:
        a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; c=a.outputs[0]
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
mat('PH_VUA',lin('#e6c98c'),T+'vua_mau.png'); mat('PH_TRAN',lin('#efe6d0'),T+'vua_mau.png'); mat('PH_MAU',vc=True); mat('PH_TRANH',tex=WORK+'/tranh.png')
mat('PH_NGOAI',tex=WORK+'/ngoai.png',emit=3.2); mat('PH_DEN',vc=True,emit=.6)
SC={'PH_GACH':.8,'PH_GO':.8,'PH_GO_DAM':.8,'PH_VUA':1.6,'PH_TRAN':1.6}
def add(me,m,col=None,mw=None,smooth=False,uv=None,grain=None):
    o=bpy.data.objects.new(me.name,me); bpy.context.collection.objects.link(o); 
    if mw is not None: me.transform(mw)
    me.materials.clear(); me.materials.append(MATS[m])
    if smooth: me.shade_smooth()
    ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); c=(*(col or (1,1,1)),1); ca.data.foreach_set('color',list(c)*len(me.loops))
    if uv is None or not me.uv_layers:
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
def box(x,y,z,sx,sy,sz,m,col=None,bev=0,rot=None,**k):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=1,affect='EDGES')
    me=bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); M=Matrix.Translation((x,y,z))
    if rot is not None: M=M@rot
    if rot is None: return add(me,m,col,M,**k)
    me.transform(rot.to_4x4()); me.transform(Matrix.Translation((x,y,z))); return add(me,m,col,None,**k)
def lathe(x,y,z,prof,m,col=None,seg=16,mw=None,cols=None):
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
    me=bpy.data.meshes.new('l'); bm.to_mesh(me); bm.free(); o=add(me,m,col,(Matrix.Translation((x,y,z))@(mw or Matrix())),smooth=True)
    if cols:
        ca=me.color_attributes['Col']
        for p,j in zip(me.polygons,fc):
            for li in p.loop_indices: ca.data[li].color=(*cols[min(j,len(cols)-1)],1)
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
# --- san, tran
quad([(-HX,-HY,0),(HX,-HY,0),(HX,HY,0),(-HX,HY,0)],'PH_GACH',[(u*HX*2/.4+.25,v*HY*2/.4+.25) for u,v in((0,0),(1,0),(1,1),(0,1))])
quad([(-HX,HY,H),(HX,HY,H),(HX,-HY,H),(-HX,-HY,H)],'PH_TRAN',[(0,0),(4,0),(4,4),(0,4)])
for k in range(-2,3): box(k*1.35,0,H-.10,.17,2*HY,.20,'PH_GO_DAM')
for s in(-1,1): box(0,s*(HY-.07),H-.14,2*HX,.14,.28,'PH_GO_DAM'); box(s*(HX-.07),0,H-.14,.14,2*HY,.28,'PH_GO_DAM')
# --- tuong tay: 3 cua so vom
W=1.16; Z0=.30; ZT=2.45
def vom(c,w,z0,zt,n=14): 
    r=w/2; return [(c-r,z0),(c+r,z0)]+[(c+r*math.cos(math.pi*i/n),zt+r*math.sin(math.pi*i/n)) for i in range(n+1)]
CW=(-2.05,0,2.05)
Mw=Matrix(((0,0,1,-HX),(1,0,0,0),(0,1,0,0),(0,0,0,1)))   # u->y, v->z, w->+x
wall2d([(-HY,0),(HY,0),(HY,H),(-HY,H)],[vom(c,W,Z0,ZT) for c in CW],.22,'PH_VUA',Mw)
for c in CW:
    # khung + song cua
    P=vom(c,W,Z0,ZT); Q=vom(c,W+.18,Z0-.09,ZT); 
    wall2d(Q,[P],.10,'PH_GO',Matrix.Translation((.05,0,0))@Mw)
    box(-HX+.06,c,Z0-.06,.26,W+.30,.06,'PH_GO')
    for s in (-1,0,1):
        box(-HX-.10,c+s*W/2*(.98 if s else 0),(Z0+ZT)/2,.05,.05,ZT-Z0,'PH_MAU',KEM)
    box(-HX-.10,c,ZT,.05,W,.06,'PH_MAU',KEM)
    for q in(.33,.66): box(-HX-.10,c,Z0+(ZT-Z0)*q,.04,W,.035,'PH_MAU',KEM)
    for a in(45,90,135): box(-HX-.10,c+math.cos(math.radians(a))*W/4,ZT+math.sin(math.radians(a))*W/4,.035,.035,W/2,'PH_MAU',KEM,rot=Matrix.Rotation(math.radians(90-a),4,'X').inverted())
    # canh chop mo vao trong
    for s in(-1,1):
        an=math.radians(17)*s; hinge=Vector((-HX+.12,c+s*(W/2+.03),0)); wd=W/2; d=Vector((math.sin(math.radians(17)),s*math.cos(math.radians(17)),0)); rz=Matrix.Rotation(math.atan2(d.y,d.x),4,'Z')
        def pc(u,z,su,sz,t=.035,rx=None):
            p=hinge+d*u; box(p.x,p.y,z,su,t,sz,'PH_MAU',XANH,rot=(rz@rx if rx else rz))
        pc(.03,(Z0+ZT)/2+.1,.06,ZT-Z0+.2);pc(wd-.03,(Z0+ZT)/2+.1,.06,ZT-Z0+.2)
        for z in(Z0+.04,(Z0+ZT)/2+.05,ZT+.16): pc(wd/2,z,wd-.12,.09)
        n=30
        for i in range(n):
            z=Z0+.14+(ZT+.02-Z0-.12)*(i+.5)/n
            if abs(z-(Z0+ZT)/2-.05)>.06: pc(wd/2,z,wd-.12,.05,.008,Matrix.Rotation(math.radians(38),4,'X'))
quad([(-HX-1.6,-5.2,-1.0),(-HX-1.6,5.2,-1.0),(-HX-1.6,5.2,5.4),(-HX-1.6,-5.2,5.4)][::-1],'PH_NGOAI',[(0,1),(1.6,1),(1.6,0),(0,0)])
# --- 3 tuong con lai
Mn=Matrix(((1,0,0,0),(0,0,-1,HY),(0,1,0,0),(0,0,0,1))); Ms=Matrix(((-1,0,0,0),(0,0,1,-HY),(0,1,0,0),(0,0,0,1))); Me=Matrix(((0,0,-1,HX),(-1,0,0,0),(0,1,0,0),(0,0,0,1)))
rect=[(-HX,0),(HX,0),(HX,H),(-HX,H)]
for M in(Mn,Ms,Me): wall2d(rect,[],.1,'PH_VUA',M)
def onwall(M,u,v,w,su,sv,sw,m,col=None,**k):
    p=M@Vector((u,v,w)); r=M.to_3x3(); d=[abs(x) for x in (r@Vector((su,sv,sw)))]; return box(*p,*d,m,col,**k)
# op chan tuong + phao chi
for M,skip in((Mn,()),(Ms,()),(Me,((-.75,.75),))):
    def segs(a,b): 
        out=[(a,b)]
        for s0,s1 in skip: out=[q for (x,y) in out for q in((x,min(y,s0)),(max(x,s1),y)) if q[1]-q[0]>.05]
        return out
    for a,b in segs(-HX,HX):
        c=(a+b)/2; l=b-a
        onwall(M,c,.08,.025,l,.16,.05,'PH_GO_DAM'); onwall(M,c,1.02,.03,l,.07,.06,'PH_GO_DAM'); onwall(M,c,.55,.008,l,.90,.016,'PH_GO')
        n=max(1,round(l/.70))
        for i in range(n): onwall(M,a+(i+.5)*l/n,.55,.02,l/n-.16,.66,.028,'PH_GO',bev=.010)
    onwall(M,0,3.18,.02,2*HX,.05,.04,'PH_GO_DAM')
for a,b in((-HY,-2.05-.7),(-2.05+.7,-.7),(.7,2.05-.7),(2.05+.7,HY)):
    box(-HX+.03,(a+b)/2,.08,.05,b-a,.16,'PH_GO_DAM'); box(-HX+.03,(a+b)/2,1.02,.06,b-a,.07,'PH_GO_DAM'); box(-HX+.01,(a+b)/2,.55,.02,b-a,.9,'PH_GO')
# --- cua dong
for s in(-1,1):
    onwall(Me,s*.36,1.12,.03,.70,2.20,.05,'PH_GO')
    for z,h in((.42,.62),(1.22,.72),(1.92,.42)): onwall(Me,s*.36,z,.055,.50,h,.03,'PH_GO',bev=.012)
    o=Me@Vector((s*.07,1.08,.09)); lathe(*o,[(0,-.03),(.03,-.02),(.034,0),(.03,.02),(0,.03)],'PH_MAU',DONG,10)
for s in(-1,1): onwall(Me,s*.77,1.20,.045,.12,2.40,.09,'PH_GO_DAM')
onwall(Me,0,2.31,.05,1.66,.16,.10,'PH_GO_DAM'); onwall(Me,0,2.62,.02,1.40,.42,.03,'PH_GO')
for i in range(9): onwall(Me,-.62+i*.155,2.62,.04,.03,.40,.03,'PH_GO_DAM')
onwall(Me,0,2.86,.045,1.66,.08,.09,'PH_GO_DAM')
# --- tranh
def tranh(M,u,v,sz,k,fr=.06,hs=None):
    hs=hs or sz; onwall(M,u,v,.025,sz+2*fr,hs+2*fr,.05,'PH_GO_DAM',bev=.012); onwall(M,u,v,.053,sz+.02,hs+.02,.006,'PH_MAU',DONG)
    a=(k%2)*.5;b=.5-(k//2)*.5; q=[M@Vector((u+x*sz/2,v+y*hs/2,.060)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]; e=.004; quad(q,'PH_TRANH',[(a+e,b+e),(a+.5-e,b+e),(a+.5-e,b+.5-e),(a+e,b+.5-e)])
tranh(Ms,0,2.12,1.30,0); tranh(Ms,-2.25,2.08,.86,2); tranh(Ms,2.25,2.08,.86,3); tranh(Me,-2.15,2.05,.9,3); tranh(Me,2.15,2.05,.9,2)
# --- ke sach tuong bac
BX,BH,BD=3.3,2.70,.34; yb=HY-.05-BD/2
def sh(x,z,sx,sz,m='PH_GO'): box(x,yb,z,sx,BD,sz,m)
box(0,HY-.06,BH/2,BX,.03,BH,'PH_GO_DAM')
cols=5; cw=BX/cols
for i in range(cols+1): sh(-BX/2+i*cw,BH/2,.045,BH)
for z in(.05,.62,1.06,1.50,1.94,2.36,BH): sh(0,z,BX+.06,.045)
box(0,yb-.02,BH+.07,BX+.16,BD+.08,.09,'PH_GO_DAM'); 
for i in range(cols): 
    box(-BX/2+(i+.5)*cw,yb-BD/2+.0,.335,cw-.07,.03,.50,'PH_GO',bev=.012); lathe(-BX/2+(i+.5)*cw,yb-BD/2-.03,.36,[(0,-.018),(.016,-.012),(.018,0),(.014,.014),(0,.018)],'PH_MAU',DONG,8)
SA=['#7a2a22','#24483f','#c79a42','#2f4668','#8c5a33','#d9c9a3','#5a2f45','#3d6b5c','#b4552f','#1f2d3a','#a78a5a','#6f7f4a']
def books(x0,x1,z,hmax):
    x=x0
    while x<x1-.03:
        w=R.uniform(.022,.055); h=hmax*R.uniform(.66,.95); d=R.uniform(.17,.24)
        if x+w>x1: break
        tl=Matrix.Rotation(R.choice([0,0,0,0,0,.10]),4,'Y'); c=lin(R.choice(SA)); box(x+w/2,yb-BD/2+.03+d/2,z+h/2,w*.94,d,h,'PH_MAU',c,rot=tl)
        if R.random()<.5: box(x+w/2,yb-BD/2+.028,z+h*.78,w*.95,.004,h*.06,'PH_MAU',DONG)
        x+=w
def binh(x,y,z,s=1,k=0,m='PH_MAU'):
    P=[[(0,0),(.055,0),(.07,.03),(.10,.12),(.095,.19),(.05,.26),(.035,.30),(.05,.34)],[(0,0),(.07,0),(.11,.06),(.12,.13),(.09,.20),(.055,.225),(.06,.24)],[(0,0),(.05,0),(.045,.04),(.08,.14),(.075,.22),(.03,.28),(.028,.36),(.045,.40)]][k%3]
    c=[[GOM,LAM,GOM,GOM,LAM,GOM,LAM],[DAT,DAT,DONG,DAT,DAT,DAT],[lin('#5f8f78')]*4+[lin('#77a88e')]*3][k%3]; lathe(x,y,z,[(r*s,h*s) for r,h in P],m,None,18,cols=c)
ZS=(.645,1.085,1.525,1.965,2.385)
for i in range(cols):
    for j,z in enumerate(ZS):
        x0=-BX/2+i*cw+.04; x1=x0+cw-.08; hm=.36 if j<3 else .30
        if i==2 and j in(1,2): continue
        r=R.random()
        if r<.62: books(x0,x1,z,hm)
        elif r<.82: books(x0,x0+(x1-x0)*.5,z,hm); binh(x1-.14,yb,z,.80,R.randrange(3))
        else: binh((x0+x1)/2-.13,yb,z,.82,R.randrange(3)); binh((x0+x1)/2+.13,yb,z,.70,R.randrange(3))
# trong dong nho giua ke
TD=[(0,0),(.20,0),(.185,.05),(.13,.12),(.125,.20),(.16,.25),(.215,.27),(.225,.30),(.215,.325),(0,.325)]
box(0,yb,1.085,.5,.26,.03,'PH_GO_DAM'); lathe(0,yb-.02,1.10,[(r*.68,h*.98) for r,h in TD],'PH_MAU',lin('#6f5a2c'),28,cols=[lin('#5c4c26'),lin('#7a6330'),lin('#5c4c26'),lin('#7a6330'),lin('#5c4c26'),lin('#8a7038')]*2)
# --- tu cho tuong nam + den ban, binh
ys=-HY+.05+.21
box(0,ys,.44,1.9,.42,.62,'PH_GO'); box(0,ys,.775,2.02,.47,.05,'PH_GO_DAM',bev=.01)
for s in(-1,1):
    for t in(-1,1): box(s*.88,ys+t*.17,.07,.08,.08,.14,'PH_GO_DAM')
for i in range(4): box(-.705+i*.47,ys+.215,.44,.41,.025,.50,'PH_GO',bev=.012); lathe(-.705+i*.47,ys+.24,.46,[(0,-.016),(.014,-.01),(.016,0),(0,.016)],'PH_MAU',DONG,8)
binh(-.35,ys,.80,1.15,0); binh(.05,ys+.03,.80,.85,1); binh(.42,ys,.80,1.0,2)
def denban(x,y,z):
    lathe(x,y,z,[(0,0),(.08,0),(.085,.02),(.03,.05),(.045,.14),(.05,.20),(.02,.28),(.014,.36)],'PH_MAU',DONG,16); lathe(x,y,z+.34,[(.15,0),(.09,.20)],'PH_DEN',lin('#ffd89a'),20)
denban(-.80,ys,.80); denban(.80,ys,.80)
# --- cay
def cay(x,y,z=0,kind=0,s=1.0):
    lathe(x,y,z,[(0,0),(.13*s,0),(.19*s,.10*s),(.21*s,.24*s),(.19*s,.34*s),(.205*s,.36*s),(.17*s,.36*s),(.165*s,.32*s),(0,.32*s)],'PH_MAU',None,20,cols=[GOM,LAM,GOM,GOM,LAM,LAM,GOM,lin('#3a2a1c')])
    V=[];F=[];C=[]; zb=z+.32*s
    def la(P,W,c):
        """dai la theo duong P, nua rong W"""
        n=len(V)
        for i,(p,w) in enumerate(zip(P,W)):
            t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); sd=t.cross(Vector((0,0,1))); sd=sd.normalized() if sd.length>1e-3 else Vector((1,0,0)); V.extend([p-sd*w+Vector((0,0,w*.25)),p,p+sd*w+Vector((0,0,w*.25))])
        for i in range(len(P)-1):
            for q in(0,1): F.append((n+3*i+q,n+3*i+q+1,n+3*i+q+4,n+3*i+q+3)); C.append(tuple(v*R.uniform(.85,1.12) for v in c))
    g=[lin('#3f6b35'),lin('#4f7f3c'),lin('#2f5a30')]
    if kind==0:  # cau canh: tau la long chim
        for k in range(13):
            a=k*2.4+R.random()*.4; L=R.uniform(.75,1.1)*s; e=R.uniform(.55,1.25); dr=Vector((math.cos(a),math.sin(a),0)); P=[Vector((x,y,zb))+dr*L*t*math.cos(e*(1-.5*t))+Vector((0,0,L*(1.45*t*math.sin(e)-.75*t*t))) for t in [i/9 for i in range(10)]]
            la(P,[.006*s]*10,g[1])
            for i in range(2,10):
                t=(P[i]-P[i-1]).normalized(); sd=t.cross(Vector((0,0,1))).normalized(); l=.26*s*math.sin(math.pi*min(1,(i+1)/10.5))+.05
                for sg in(-1,1):
                    q=P[i]; d=(sd*sg+t*.55).normalized(); la([q,q+d*l*.5+Vector((0,0,.02)),q+d*l+Vector((0,0,-.05*s))],[.006,.014*s,.002],R.choice(g))
    else:  # la to
        for k in range(15):
            a=k*2.4+R.random()*.5; L=R.uniform(.45,.85)*s; e=R.uniform(.7,1.35); dr=Vector((math.cos(a),math.sin(a),0)); b=Vector((x,y,zb)); m=b+dr*L*.45*math.cos(e)+Vector((0,0,L*math.sin(e))); la([b,(b+m)/2+Vector((0,0,.03)),m],[.006]*3,g[2])
            l=R.uniform(.24,.36)*s; la([m,m+dr*l*.3+Vector((0,0,.03)),m+dr*l*.65+Vector((0,0,-.0)),m+dr*l+Vector((0,0,-.10))],[.01,l*.36,l*.32,.004],R.choice(g))
    me=bpy.data.meshes.new('cay'); me.from_pydata(V,[],F); o=add(me,'PH_MAU'); ca=me.color_attributes['Col']
    for p,c in zip(me.polygons,C):
        for li in p.loop_indices: ca.data[li].color=(*c,1)
cay(-HX+.45,HY-.45,0,0,1.25); cay(HX-.45,HY-.45,0,1,1.35); cay(-HX+.45,-HY+.45,0,1,1.25); cay(HX-.45,-HY+.45,0,0,1.2)
# --- den long 4 goc
LC=['#d8402c','#e8a82e','#3a8f7a','#c85a8a']
for i,(x,y) in enumerate(((-2.35,2.35),(2.35,2.35),(-2.35,-2.35),(2.35,-2.35))):
    z=2.95; box(x,y,(z+.30+H)/2,.008,.008,H-z-.30,'PH_MAU',(.05,.04,.03)); c=lin(LC[i]); n=10
    lathe(x,y,z,[(.09,-.24)]+[(.07+.17*math.cos(a)**.8,.24*math.sin(a)) for a in [math.radians(-75+150*k/n) for k in range(n+1)]]+[(.09,.24)],'PH_DEN',c,16)
    for zz in(-.255,.245): lathe(x,y,z+zz,[(0,0),(.095,0),(.095,.02),(0,.02)],'PH_MAU',lin('#3a1d10'),14)
    lathe(x,y,z-.52,[(.004,.26),(.022,.22),(.028,.0)],'PH_MAU',c,8)
# --- ghe quanh ban
def ghe(a):
    M=Matrix.Rotation(a,4,'Z'); 
    def b(x,y,z,sx,sy,sz,m='PH_GO',rx=0,**k):
        p=M@Vector((x,y,z)); box(*p,sx,sy,sz,m,rot=M@Matrix.Rotation(rx,4,'X'),**k)
    y=-1.52; b(0,y,.44,.46,.44,.045,bev=.010); b(0,y,.40,.42,.40,.05,'PH_GO_DAM')
    for s in(-1,1): b(s*.19,y+.18,.20,.045,.045,.41); b(s*.19,y-.19,.24,.045,.045,.48); b(s*.20,y-.235,.74,.042,.042,.58,rx=.16); b(s*.19,y,.18,.03,.36,.03)
    b(0,y-.275,1.00,.50,.035,.10,rx=.16,bev=.008); b(0,y-.225,.60,.40,.03,.05,rx=.16)
    for k in(-2,-1,0,1,2): b(k*.065,y-.25,.79,.022,.014,.36,rx=.16)
for k in range(4): ghe(k*math.pi/2)
# --- chan ban + yem (mat ban la khoi rieng trong tro choi)
for s in(-1,1):
    for t in(-1,1): lathe(s*1.06,t*1.06,0,[(0,0),(.035,0),(.05,.03),(.035,.08),(.05,.20),(.062,.36),(.05,.46),(.065,.50),(.065,.722)],'PH_GO_DAM',None,14)
    box(s*1.06,0,.655,.035,2.0,.13,'PH_GO_DAM'); box(0,s*1.06,.655,2.0,.035,.13,'PH_GO_DAM')
# --- noi tat ca + lightmap uv
bpy.ops.object.select_all(action='DESELECT')
NG=[o for o in OBJ if o.data.materials[0].name=='PH_NGOAI'][0]; NG.visible_shadow=False; NG.name='NGOAI'; OBJ.remove(NG)
for o in OBJ: o.select_set(True)
bpy.context.view_layer.objects.active=OBJ[0]; bpy.ops.object.join(); room=bpy.context.object; room.name='PHONG'; me=room.data
print('tris',sum(len(p.vertices)-2 for p in me.polygons),'mats',[m.name for m in me.materials])
l=me.uv_layers.new(name='LM'); me.uv_layers.active=l
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.0016,area_weight=0,scale_to_bounds=False,margin_method='FRACTION')
bpy.ops.object.mode_set(mode='OBJECT')
# vat che sang: mat ban va hom ban co (khong xuat)
def occ(n,x,y,z,sx,sy,sz,c):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z)); o=bpy.context.object; o.scale=(sx,sy,sz); o.name=n; m=bpy.data.materials.new(n); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1); o.data.materials.append(m)
occ('CHE_BAN',0,0,.738,2.432,2.432,.026,lin('#6b3a1c')); occ('CHE_HOM',0,0,.765,.704,.704,.03,lin('#9c6a38'))
bpy.ops.wm.save_as_mainfile(filepath=WORK+'/room.blend')
