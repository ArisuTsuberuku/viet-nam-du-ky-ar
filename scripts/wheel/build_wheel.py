import os
REPO=os.path.abspath(__file__)
for _ in range(3): REPO=os.path.dirname(REPO)
REPO=REPO.replace('\\','/'); WORK=os.environ.get('ROOM_WORK',REPO+'/art/tmp_tex/room_work'); os.makedirs(WORK,exist_ok=True)
import numpy as np,re,sys; from glbw import *
S=open(REPO+'/public/app/wheelSim.js').read(); g=lambda k:np.array(eval(re.search(k+r': (\[\[.*?\]\])',S)[1]))
ST=[tuple(x) for x in g('STATOR')]; RO=[tuple(x) for x in g('ROTOR')]
old=read(WORK+'/wheel_old.glb'); D={}
sg=53
# than trong: chan loe, eo, tang phinh
body=[(4.98,0,.99),(4.98,.10,.965),(4.66,.38,.87),(4.45,.74,.76),(4.44,1.08,.585),(4.54,1.17,.55),(4.80,1.26,.49),(4.97,1.45,.40),(5.02,1.72,.25),(4.97,2.02,.10),(4.88,2.22,.01)]
D['than']=lathe(body,sg,'MAT_BRONZE_DRUM',60,('strip',),4)
D['vanh']=lathe([(4.88,2.22,.98),(4.84,2.27,.92),(4.42,2.27,.05),(4.40,2.265,0)],sg,'MAT_BRONZE_DRUM',50,('strip',),6)
lip=[(4.40,2.265),(4.37,2.30),(4.34,2.30),(4.325,2.275),(4.335,2.24),(4.40,2.19)]
D['go_dong']=cat([lathe(lip,sg,'MAT_BRASS_TRIM',80),lathe([(3.60,1.29),(3.585,1.262),(3.565,1.262),(3.56,1.18)],sg,'MAT_BRASS_TRIM',80)])
D['long']=lathe([(4.40,2.19)]+ST[1:],sg,'MAT_WOOD_MID',70,('strip',),6,flip=False)
D['long'][3][:,1]*=.35
# chot dong hinh thoi (tru nam)
studs=[]
for k in range(8):
    a=k*np.pi/4; r=3.84; t=np.linspace(0,2*np.pi,9)[:-1]
    V=[];F=[]; ends=[(-.25,0),(-.12,.075),(.12,.075),(.25,0)]
    for x,q in ends: V+=[(x,q*np.cos(u)*.85,q*np.sin(u)*1.25) for u in t] if q else [(x,0,0)]*8
    for i in range(3):
        for j in range(8): j2=(j+1)%8; F+=[[i*8+j,i*8+j2,i*8+8+j2],[i*8+j,i*8+8+j2,i*8+8+j]]
    V=np.array(V,float); F=np.array(F); n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); F=F[np.linalg.norm(n,axis=1)>1e-6]; m=flat(V,F,'MAT_BRASS_TRIM'); c=m[1].copy()
    if ((m[2]*np.sign(c)*[0,1,1]).sum()<0): m=(m[0],m[1],-m[2],None,m[4][:,::-1])
    rad=k%2==0; R=roty((np.pi/2 if rad else 0)-a); 
    tilt=np.array([[1,0,0],[0,1,0],[0,0,1.]])
    if rad: ang=np.arctan2(1.6-1.46,3.92-3.76)*.9; ca,sa=np.cos(ang),np.sin(ang); # nghieng theo suon
    else: ang=0; ca,sa=1,0
    T=np.array([[ca,-sa,0],[sa,ca,0],[0,0,1]]); 
    p=(np.sin(a)*r,1.60,-np.cos(a)*r); m2=xf(m,T); 
    # truc x cuc bo -> huong ban kinh ra ngoai (rad) hoac tiep tuyen
    ex=np.array([np.sin(a),0,-np.cos(a)]) if rad else np.array([np.cos(a),0,np.sin(a)]); ey=np.array([0,1,0.]); ez=np.cross(ex,ey); studs.append(xf(m2,np.stack([ex,ey,ez],1),p))
D['chot']=cat(studs)
# mam quay
D['so']=lathe([(3.555,1.24),RO[0],RO[1]],56,'MAT_WOOD_LIGHT',30,('planar',3.55))
D['hoc']=lathe([RO[1],(2.83,.945),RO[2],RO[3],RO[4]],56,'MAT_WOOD_LIGHT',30,('planar',3.55))
D['go_mam']=cat([lathe([(3.56,1.18),(3.56,1.25),(3.535,1.262),(3.50,1.232)],sg,'MAT_BRASS_TRIM',80),lathe([(2.18,.94),(2.16,1.15),(2.13,1.175),(2.09,1.165),(2.06,1.12)],sg,'MAT_BRASS_TRIM',80)])
D['non']=lathe([(2.08,1.12),(1.98,1.19),(1.70,1.30),(1.38,1.45),(1.05,1.62),(.72,1.77),(.4,1.86),(.24,1.90)],40,'MAT_BRONZE_DRUM',60,('planar',2.08))
fr=[]
for k in range(14):
    a=(k+.5)*2*np.pi/14; b=rbox(.70,.30,.056,.02,'MAT_BRASS_TRIM'); ex=np.array([np.sin(a),0,-np.cos(a)]); ey=np.array([0,1,0.]); ez=np.cross(ex,ey); fr.append(xf(b,np.stack([ex,ey,ez],1),(ex[0]*2.51,1.05,ex[2]*2.51)))
D['vach']=cat(fr)
# bi thep min
def sph(r,a,b,mat):
    p=[(r*np.sin(t),r*np.cos(t)) for t in np.linspace(0,np.pi,b+1)]; p[0]=(1e-6,r);p[-1]=(1e-6,-r); m=lathe(p,a,mat,180); return (m[0],m[1],m[1]/np.linalg.norm(m[1],axis=1,keepdims=True),None,m[4])
bi=sph(.2,16,10,'MAT_MARBLE_STEEL')
def nm(n): m=old[n]; return m
M={'MAT_BRONZE_DRUM':([.69,.47,.23,1],.9,.35),'MAT_BRASS_TRIM':([.85,.65,.23,1],.95,.26),'MAT_WOOD_MID':([.45,.28,.14,1],0,.4),'MAT_WOOD_LIGHT':([.76,.58,.36,1],0,.5),'MAT_MARBLE_STEEL':([.93,.94,.96,1],1,.07),'MAT_RUBY_KNOB':([.82,.05,.12,1],.1,.15),'MAT_BRONZE_DARK':([.40,.25,.11,1],.9,.38)}
M={k:{'pbrMetallicRoughness':{'baseColorFactor':v[0],'metallicFactor':v[1],'roughnessFactor':v[2]}} for k,v in M.items()}
N=[('ROOT_BRONZE_DRUM_WHEEL',None,[],None),('DRUM_BASE','ROOT_BRONZE_DRUM_WHEEL',[],None),('DRUM_ROTOR','ROOT_BRONZE_DRUM_WHEEL',[],None),('DRUM_KNOB','ROOT_BRONZE_DRUM_WHEEL',[],None)]
for n,k,p in (('DRUM_BODY','than','DRUM_BASE'),('DRUM_RIM_TOP','vanh','DRUM_BASE'),('DRUM_BRASS_RACEWAY','go_dong','DRUM_BASE'),('DRUM_BOWL_WOOD','long','DRUM_BASE'),('DRUM_DEFLECTORS','chot','DRUM_BASE'),('DRUM_DIAL_PLATE','so','DRUM_ROTOR'),('DRUM_POCKETS','hoc','DRUM_ROTOR'),('DRUM_INNER_CATCH_RING','go_mam','DRUM_ROTOR'),('DRUM_CENTER_CONE','non','DRUM_ROTOR'),('DRUM_DIVIDERS','vach','DRUM_ROTOR')): N.append((n,p,[D[k]],None))
for n in ('DRUM_FROGS_AND_CROSS','DRUM_MINI_BODY','DRUM_RUBY_TIPS','DRUM_SHAFT','DRUM_SUN_FACE'): N.append((n,'DRUM_KNOB',[nm(n)],None))
N.append(('DRUM_MARBLE','ROOT_BRONZE_DRUM_WHEEL',[bi],None))
print(write(REPO+'/public/models/bronze_drum_wheel.glb',N,M,'build_wheel.py')); print({k:len(v[4]) for k,v in D.items()})
