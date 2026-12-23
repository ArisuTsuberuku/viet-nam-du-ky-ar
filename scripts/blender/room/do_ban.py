"""do_ban.py — do bay o bon goc ban choi: khay tra men lam, bo do tham hiem (ban do cu, la ban, kinh lup, ong nhom),
den dau va sach, so tay va ong but. Kich thuoc that (met), trong tro choi nhan 75. Xuat public/models/do_ban.glb:
TRA, THAM_HIEM, DEN, SO_TAY (mot luoi moi cum), KIM (kim la ban), KINH (kinh trong suot), LUA (ngon lua)."""
import os,sys
os.environ['ROOM_ATLAS']='do_ban.png'; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit,json,struct
import numpy as np
kit.AW=kit.AH=1024.; kit.WHITE=(1000/1024,1-1000/1024); W1=kit.WHITE
GO1,NAU,DEN_,DA=lin('#6b3a1e'),lin('#4a2412'),lin('#1a1512'),.5+.5*.62
BONG=.5+.5*.30
def uvp(x,y): return (x/1024,1-y/1024)
def mesh(V,F,U=None,col=(1,1,1),rm=BONG,smooth=True,C=None):
    me=bpy.data.meshes.new('m'); me.from_pydata([tuple(v) for v in V],[],F); l=me.uv_layers.new(name='UVMap')
    for lp in me.loops: l.data[lp.index].uv=U[lp.vertex_index] if U else W1
    o=add(me,'PH_MAU',col,None,smooth=smooth,uv=1,rm=rm)
    if C:
        ca=me.color_attributes['Col']
        for lp in me.loops: ca.data[lp.index].color=(*C[lp.vertex_index],rm)
    return o
def dia(x,y,z,r,col=(1,1,1),rm=BONG,o=None,n=28,rot=0,bow=0):
    """mat tron nam ngang; o=(tam x, tam y, ban kinh) px cua tam ghep"""
    V=[(x,y,z+bow)]+[(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n),z) for i in range(n)]
    U=None if not o else [uvp(o[0],o[1])]+[uvp(o[0]+o[2]*math.cos(2*math.pi*i/n+rot),o[1]-o[2]*math.sin(2*math.pi*i/n+rot)) for i in range(n)]
    return mesh(V,[(0,1+i,1+(i+1)%n) for i in range(n)],U,col,rm)
def ong(P,rr,col=(1,1,1),rm=BONG,seg=10,dep=1,cap=True):
    """ong cong theo duong P, ban kinh rr"""
    P=[Vector(p) for p in P]; V=[];F=[]; up=Vector((0,0,1))
    for i,p in enumerate(P):
        t=(P[min(i+1,len(P)-1)]-P[max(0,i-1)]).normalized(); a=t.cross(up); a=a.normalized() if a.length>1e-3 else Vector((1,0,0)); b=a.cross(t).normalized(); r=rr[i] if isinstance(rr,(list,tuple)) else rr
        V+=[p+a*r*math.cos(2*math.pi*k/seg)*dep+b*r*math.sin(2*math.pi*k/seg) for k in range(seg)]
    for i in range(len(P)-1): F+=[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for k in range(seg)]
    if cap: F+=[tuple(range(seg))[::-1],tuple((len(P)-1)*seg+k for k in range(seg))]
    return mesh(V,F,None,col,rm)
def bez(a,b,c,d,n=10): 
    a,b,c,d=map(Vector,(a,b,c,d)); return [a*(1-t)**3+b*3*t*(1-t)**2+c*3*t*t*(1-t)+d*t**3 for t in [i/n for i in range(n+1)]]
def tam(fn,nx,ny,uvb,col=(1,1,1),rm=VAI,lat=False):
    """tam mong cong: fn(u,v)->diem"""
    V=[fn(i/nx,j/ny) for j in range(ny+1) for i in range(nx+1)]; U=[uvp(uvb[0]+(uvb[2]-uvb[0])*i/nx,uvb[3]+(uvb[1]-uvb[3])*j/ny) for j in range(ny+1) for i in range(nx+1)]; q=nx+1
    return mesh(V,[(j*q+i,j*q+i+1,j*q+q+i+1,j*q+q+i) for j in range(ny) for i in range(nx)],U,col,rm)
def hop(x,y,z,sx,sy,sz,col=(1,1,1),rm=GO_SON,bev=.002,rz=0,**k): return box(x,y,z,sx,sy,sz,'PH_MAU',col,bev=bev,rot=Matrix.Rotation(rz,4,'Z'),rm=rm,**k)
CUM={}
def cum(ten,keep=()):
    """gop cac vat vua dung thanh mot luoi, dat ten"""
    L=[o for o in kit.OBJ if o not in keep]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active=L[0]
    if len(L)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active; o.name=ten; CUM[ten]=o; kit.OBJ.clear(); return o
BAND=(0,0,1024,256)
# ---------------------------------------------------------------- TRA: khay son then, am men lam, bon chen
gom(0,0,0,[(.112,0),(.126,.002),(.132,.010),(.133,.018),(.129,.020),(.124,.012),(.119,.008)],None,lin('#5a1712'),BONG,40,8,smooth=0); dia(0,0,.008,.120,lin('#d8a27a'),BONG,(896,384,126),40)
gom(0,0,.0205,[(.1335,-.002),(.131,.0012),(.1285,-.002)],None,DONG,DONG_B,40,3,smooth=0)
ax,ay=-.018,.022
gom(ax,ay,.008,[(.030,0),(.033,.003),(.050,.016),(.0615,.036),(.060,.052),(.046,.068),(.031,.076),(.030,.079)],BAND,seg=32,n=15); gom(ax,ay,.008,[(.0335,.077),(.034,.080),(.029,.0865),(.016,.092),(.007,.094),(.0055,.097),(.009,.1015),(.0085,.106),(0,.109)],(0,180,1024,256),seg=28,n=13)
a=math.radians(-28); dx,dy=math.cos(a),math.sin(a); S=lambda r,z:(ax+dx*r,ay+dy*r,.008+z)
ong(bez(S(.052,.026),S(.088,.024),S(.080,.066),S(.108,.079),10),[.0135,.0125,.0112,.010,.009,.0082,.0075,.007,.0066,.0062,.0064],lin('#e8ebe4'),MEN,12,cap=False); ong(bez(S(-.050,.060),S(-.098,.078),S(-.104,.018),S(-.053,.022),12),[.0062]*13,lin('#dfe3dc'),MEN,10,1.35)
def chen(x,y,z,s=1,tra=True):
    gom(x,y,z,[(.0125*s,0),(.0135*s,.003),(.0200*s,.012),(.0245*s,.026),(.0260*s,.034)],BAND,seg=22,n=8); gom(x,y,z,[(.0260*s,.034),(.0250*s,.0342),(.0225*s,.022),(.0225*s,.0215)],None,lin('#e9ece6'),MEN,22,4,smooth=0)
    dia(x,y,z+.025,.0236*s,lin('#6e3408') if tra else lin('#e9ece6'),.5+.5*.06,n=22)
for i,(r,t) in enumerate(((.087,-78),(.088,-122),(.085,195),(.086,70))):
    x,y=r*math.cos(math.radians(t)),r*math.sin(math.radians(t)); gom(x,y,.008,[(.018,0),(.030,.002),(.036,.006),(.035,.0066),(.028,.0034),(0,.003)],(0,220,1024,256),seg=24,n=6,smooth=0) if i<2 else None; chen(x,y,.012 if i<2 else .008)
cum('TRA')
# ---------------------------------------------------------------- THAM_HIEM: ban do cu, la ban, kinh lup, ong nhom
def bd(u,v):
    x,y=(u-.5)*.190,(v-.5)*.190; e=max(0,abs(u-.5)*2-.80)/.2; f=max(0,abs(v-.5)*2-.86)/.14; return (x-.002*e,y,.0012+.013*e**2+.006*f**2+.0009*math.sin(9*u)*math.sin(7*v))
tam(bd,16,14,(4,260,508,764))
lx,ly=-.133,-.066; gom(lx,ly,.002,[(.028,0),(.031,.001),(.0325,.005),(.0325,.010),(.0315,.013),(.0290,.0138),(.0285,.0112)],None,DONG,DONG_B,32,8,smooth=0); dia(lx,ly,.0132,.0286,(1,1,1),BONG,(640,384,124),32,rot=.5)
M=Matrix.Translation((lx-.026,ly+.021,.0145))@Matrix.Rotation(math.radians(141),4,'Z')@Matrix.Rotation(math.radians(-68),4,'Y')   # nap mo
gom(0,0,0,[(.0325,0),(.0325,.004),(.030,.0068),(.018,.0085),(0,.009)],None,DONG,DONG_B,32,7,smooth=0,mw=M@Matrix.Translation((.0325,0,0))); gom(0,0,0,[(.0312,.0002),(.029,.003),(0,.0045)],None,lin('#a87f35'),.5*.5,32,3,smooth=0,mw=M@Matrix.Translation((.0325,0,0)))
gx,gy=-.040,.034; T1=Matrix.Translation((gx,gy,.0085)); gom(0,0,0,[(.0290,-.0035),(.0325,-.0035),(.0335,0),(.0325,.0035),(.0290,.0035),(.0285,0),(.0290,-.0035)],None,DONG,DONG_B,32,7,smooth=0,mw=T1)
h=math.radians(195); u=Vector((math.cos(h),math.sin(h),0)); hz=Matrix.Rotation(h,4,'Z')@Matrix.Rotation(math.pi/2,4,'Y'); gom(0,0,0,[(.0045,0),(.0050,.010),(.0062,.012),(.0062,.016),(.0050,.018)],None,DONG,DONG_B,14,5,smooth=0,mw=Matrix.Translation(Vector((gx,gy,.0085))+u*.031)@hz); gom(0,0,0,[(.0052,0),(.0066,.010),(.0072,.030),(.0060,.050),(.0068,.062),(0,.067)],None,lin('#5a2a14'),GO_SON,14,10,mw=Matrix.Translation(Vector((gx,gy,.0085))+u*.049)@hz)
o1=math.radians(4); ou=Vector((math.cos(o1),math.sin(o1),0)); oz=Matrix.Rotation(o1,4,'Z')@Matrix.Rotation(math.pi/2,4,'Y'); ob=Vector((-.088,-.124,.0155))
gom(0,0,0,[(0,.002),(.0125,.002),(.0150,0),(.0150,.008),(.0138,.010),(.0138,.058),(.0150,.060),(.0150,.066),(.0118,.066),(.0118,.112),(.0130,.114),(.0130,.119),(.0096,.119),(.0096,.156),(.0122,.158),(.0122,.166),(.0095,.166),(0,.164)],None,DONG,DONG_B,22,18,smooth=0,mw=Matrix.Translation(ob)@oz,shade=lambda t,i:(*lin('#4a2010'),.5+.5*.5) if 5/17-.02<t<5/17+.02 or 4/17-.02<t<4/17+.02 else (*DONG,DONG_B))
cum('THAM_HIEM')
mesh([(-.0225,0,0),(0,-.0030,0),(0,.0030,0),(0,0,.0012)],[(0,1,3),(0,3,2)],None,lin('#d8d4c8'),.5*.35,False); mesh([(.0225,0,0),(0,.0030,0),(0,-.0030,0),(0,0,.0012)],[(0,1,3),(0,3,2)],None,lin('#a8231a'),BONG,False); gom(0,0,-.0012,[(.0022,0),(.0022,.0028),(0,.0034)],None,DONG,DONG_B,12,3,smooth=0); k=cum('KIM'); KIM=(lx,ly,.0155)
# ---------------------------------------------------------------- DEN: den dau va chong sach
ex,ey=-.030,.030
gom(ex,ey,0,[(.040,0),(.0425,.003),(.036,.009),(.018,.016),(.0125,.026),(.0145,.034),(.030,.043),(.0415,.058),(.0395,.072),(.026,.083),(.0205,.086)],BAND,seg=30,n=20); gom(ex,ey,.085,[(.0200,0),(.0235,.001),(.0235,.009),(.0270,.011),(.0270,.014),(.0150,.017),(.0110,.022),(.0050,.024),(.0045,.030)],None,DONG,DONG_B,26,9,smooth=0)
gom(0,0,0,[(.0022,0),(.0022,.018),(.0075,.018),(.0075,.0205),(0,.0205)],None,DONG,DONG_B,14,5,smooth=0,mw=Matrix.Translation((ex+.022,ey-.006,.0905))@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Rotation(.3,4,'X'))
def sach_nam(x,y,z,k,rz,w=.108,l=.146,t=.022):
    """sach nam, bia truoc ngua len; k=0,1 co bia, gay o canh trai"""
    M=Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z'); P=lambda a,b,c:M@Vector((a,b,c)); b=(192*(k%2)+2,770,192*(k%2)+190,1022); g=384+48*(k%4); c0=uvp(192*(k%2)+96,776); hw,hl=w/2,l/2
    V=[];F=[];U=[]
    def q(ps,uv): n=len(V); V.extend(ps); F.append((n,n+1,n+2,n+3)); U.extend(uv)
    q([P(-hw,-hl,t),P(hw,-hl,t),P(hw,hl,t),P(-hw,hl,t)],[uvp(b[0],b[3]),uvp(b[2],b[3]),uvp(b[2],b[1]),uvp(b[0],b[1])])
    N=5; arc=[(-hw-.005*math.sin(math.pi*i/N),t*(1-i/N)) for i in range(N+1)]
    for i in range(N): (x0,z0),(x1,z1)=arc[i],arc[i+1]; q([P(x0,-hl,z0),P(x0,hl,z0),P(x1,hl,z1),P(x1,-hl,z1)],[uvp(g+47-46*i/N,1022),uvp(g+47-46*i/N,770),uvp(g+47-46*(i+1)/N,770),uvp(g+47-46*(i+1)/N,1022)])
    for z0,z1 in((0,.0022),(t-.0022,t)):
        for A,B in(((-hw,-hl),(hw,-hl)),((hw,-hl),(hw,hl)),((hw,hl),(-hw,hl))): q([P(*A,z0),P(*B,z0),P(*B,z1),P(*A,z1)],[c0]*4)
    o=mesh(V,F,U,(1,1,1),VAI,False); e=.0035
    mesh([P(-hw,-hl+e,.0022),P(hw-e,-hl+e,.0022),P(hw-e,-hl+e,t-.0022),P(-hw,-hl+e,t-.0022),P(hw-e,hl-e,.0022),P(hw-e,hl-e,t-.0022),P(-hw,hl-e,.0022),P(-hw,hl-e,t-.0022)],[(0,1,2,3),(1,4,5,2),(4,6,7,5)],None,GIAY,VAI,False)
sach_nam(.060,-.032,0,2,math.radians(14),.118,.158,.026); sach_nam(.062,-.030,.0265,1,math.radians(-6),.110,.150,.021); sach_nam(.058,-.034,.048,0,math.radians(22),.100,.138,.018)
# mat kinh tron gong dong dat tren sach
bz=.0668; gm=Matrix.Translation((.058,-.036,bz))@Matrix.Rotation(math.radians(200),4,'Z')
for s in(-1,1): gom(0,0,0,[(.0148,-.0008),(.0162,0),(.0148,.0008),(.0138,0),(.0148,-.0008)],None,DONG,DONG_B,22,5,smooth=0,mw=gm@Matrix.Translation((s*.0205,0,.0148))@Matrix.Rotation(math.radians(78),4,'X')); ong([gm@Vector((s*.0360,0,.018)),gm@Vector((s*.0375,.020,.0165)),gm@Vector((s*.0375,.052,.010)),gm@Vector((s*.0360,.064,.0012))],.0010,DONG,DONG_B,6)
ong([gm@Vector((-.0065,0,.0165)),gm@Vector((0,-.001,.0195)),gm@Vector((.0065,0,.0165))],.0011,DONG,DONG_B,6)
cum('DEN')
# ---------------------------------------------------------------- SO_TAY: so mo, ong but tre, nghien muc
sr=Matrix.Rotation(math.radians(-16),4,'Z'); sb=Vector((.004,-.034,0))
for s,ub in((-1,(514,514,766,766)),(1,(770,514,1022,766))):
    f=lambda u,v,s=s:sb+sr@Vector((((u-1) if s<0 else u)*.084,(v-.5)*.128,.0045+.0085*math.sin(math.pi*min(1,((1-u) if s<0 else u)*1.02)**.55)*(.25+.75*(1-((1-u) if s<0 else u))))); tam(f,10,4,ub,(1,1,1),VAI)
q=[sb+sr@Vector((x*.087,y*.067,z)) for z in(0,.0035) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]; mesh(q,[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],None,lin('#5a2417'),VAI,False)
for y0 in(-.0640,.0640): f=[]; V=[sb+sr@Vector(((i/20*2-1)*.084,y0,z)) for i in range(21) for z in(.0036,.0045+.0085*math.sin(math.pi*min(1,abs(i/20*2-1)*1.02)**.55)*(.25+.75*(1-abs(i/20*2-1))))]; mesh(V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(20)],None,GIAY,VAI,False)
# but may tren so
p0=sb+sr@Vector((.020,-.030,.0190)); d=(sr@Vector((.75,.62,.02))).normalized(); bm_=Matrix.Translation(p0)@d.to_track_quat('Z','Y').to_matrix().to_4x4(); gom(0,0,-.0,[(.0004,0),(.0016,.010),(.0034,.018),(.0044,.026),(.0048,.060),(.0053,.061),(.0053,.064),(.0050,.065),(.0046,.108),(.0020,.112),(0,.1125)],None,DEN_,MEN,14,11,smooth=0,mw=bm_,shade=lambda t,i:(*DONG,DONG_B) if t<.25 or .45<t<.72 else (*lin('#1c2f28'),MEN))
# ong but tre + but long
tx,ty=-.066,.062; gom(tx,ty,0,[(.0275,0),(.0285,.002),(.0275,.040),(.0280,.078),(.0265,.092),(.0235,.092),(.0230,.030)],(578,770,702,1022),(1,1,1),.5+.5*.45,24,7,smooth=0,rep_u=1); dia(tx,ty,.032,.0232,lin('#1a120a'),VAI,n=20)
for i,(aa,ti,L,c) in enumerate(((.4,.16,.150,'#6b3a1e'),(2.3,.20,.162,'#1f1a18'),(3.9,.13,.142,'#8a5a2a'),(5.3,.22,.156,'#5a1712'))):
    dr=Vector((math.cos(aa)*math.sin(ti),math.sin(aa)*math.sin(ti),math.cos(ti))); m0=Matrix.Translation(Vector((tx,ty,.020))-Vector((dr.x,dr.y,0))*.05)@dr.to_track_quat('Z','Y').to_matrix().to_4x4(); gom(0,0,0,[(.0030,0),(.0032,L-.034),(.0046,L-.030),(.0052,L-.024),(.0066,L-.014),(.0048,L-.004),(.0005,L+.006)],None,lin(c),GO_SON,10,7,smooth=0,mw=m0,shade=lambda t,k,c=c:(*lin(c),GO_SON) if t<.4 else (*lin('#e9e0cc'),VAI) if t<.75 else (*lin('#2a2420'),VAI))
# nghien da + thoi muc
nx,ny=.066,.066; R0=Matrix.Translation((nx,ny,0))@Matrix.Rotation(math.radians(24),4,'Z')
box(nx,ny,.0065,.066,.050,.013,'PH_MAU',lin('#23262a'),bev=.003,rot=Matrix.Rotation(math.radians(24),4,'Z'),rm=.5+.5*.40); gom(0,0,0,[(.0215,.0132),(.0205,.0142),(.0190,.0138),(.0180,.0125)],None,lin('#2c3035'),.5+.5*.35,26,4,smooth=0,mw=R0@Matrix.Translation((-.006,0,0))); q=R0@Vector((-.006,0,.0131)); dia(q.x,q.y,.0131,.0182,lin('#08090c'),.5+.5*.05,n=26); q=R0@Vector((.030,-.038,.005)); hop(q.x,q.y,.0050,.040,.011,.010,lin('#15100e'),.5+.5*.35,.0015,math.radians(8)); q=R0@Vector((.022,-.0395,.0102)); hop(q.x,q.y,.0102,.016,.0062,.0008,DONG,DONG_B,0,math.radians(8))
cum('SO_TAY')
# ---------------------------------------------------------------- kinh trong suot, ngon lua
gom(ex,ey,.099,[(.0205,0),(.0230,.006),(.0315,.024),(.0325,.036),(.0265,.056),(.0175,.074),(.0150,.092),(.0158,.106)],None,(1,1,1),MEN,26,13); K1=cum('KINH_DEN'); dia(gx,gy,.0085,.0288,(1,1,1),MEN,n=28,bow=.0045); K2=cum('KINH_LUP')
gom(ex,ey,.112,[(.0012,0),(.0052,.006),(.0066,.012),(.0050,.021),(.0020,.031),(0,.038)],None,(1,1,1),VAI,12,10); cum('LUA')
tot=0
for n,o in CUM.items(): t=sum(len(p.vertices)-2 for p in o.data.polygons); tot+=t; print('cum',n,t)
print('tong',tot)
json.dump({'KIM':KIM,'LUA':(ex,ey,.112),'KINH_LUP':(gx,gy)},open(WORK+'/do_ban.json','w'))
bpy.ops.wm.save_as_mainfile(filepath=WORK+'/do_ban.blend')
