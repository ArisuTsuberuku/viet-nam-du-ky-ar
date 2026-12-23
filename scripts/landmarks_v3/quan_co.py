"""Bon quan co ban 3: co gai ao dai (tac bang statue_sculpt/co_gai.py), thuyen buom, trong dong, den long Hoi An.
python quan_co.py [ra.glb]. Vat lieu MAT_TOKEN_i duoc scene3d nhuom mau nguoi choi, MAT_FIX_* giu nguyen mau.
Don vi 1 = 1 cm mo hinh (quan cao khoang 85-95)."""
import sys,json,struct,os
from mau import *
MAT.update({'nc':(None,None,1,.40,.04,''),'ncgo':('go','go_n',18,.46,0,''),'ncvai':('vua','vua_n',18,.72,0,''),'nclua':(None,None,1,.5,.0,''),'vang':(None,None,1,.3,.62,''),'dong':(None,None,1,.4,.55,''),'min':(None,None,1,.72,0,''),'da_':(None,None,1,.62,0,''),'toc':(None,None,1,.38,0,'')})
V_='#d9a640'; NC='#ffffff'
def de(s,mat=None):
    """de tien go/dong: vanh mau nguoi choi, chi vang, mat tren"""
    s.lathe('nc',[(26.2,0),(27,.8),(27,3.0),(25.8,4.2)],0,0,0,40,NC); s.lathe('vang',[(25.8,4.2),(26.2,4.7),(25.8,5.4),(24.6,5.6)],0,0,0,40,V_); s.lathe('nc',[(24.6,5.6),(23.6,6.0),(23.4,7.0)],0,0,0,40,NC); s.lathe('vang',[(23.4,7.0),(22.9,7.6),(22.2,7.7)],0,0,0,40,V_)
    if mat: s.lathe(mat[0],[(22.2,7.7),(0,7.7)],0,0,0,40,mat[1])
def _dec(V,T,n,lo=0):
    import bpy
    me=bpy.data.meshes.new('t'); me.from_pydata(V.tolist(),[],T.tolist()); o=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(o)
    if len(T)>n: md=o.modifiers.new('d','DECIMATE'); md.ratio=n/len(T)
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); e=o.evaluated_get(dg).to_mesh()
    if lo:
        import bmesh; b=bmesh.new(); b.from_mesh(e); bmesh.ops.holes_fill(b,edges=[q for q in b.edges if q.is_boundary],sides=lo); bmesh.ops.triangulate(b,faces=b.faces[:]); e=bpy.data.meshes.new('v'); b.to_mesh(e); b.free()
    e.calc_loop_triangles(); v=A([q.co[:] for q in e.vertices]); nn=A([q.normal[:] for q in e.vertices]); t=A([q.vertices[:] for q in e.loop_triangles]); bpy.data.objects.remove(o); return v,nn,t
def co_gai(s):
    import os
    f=next(p for p in(os.path.join(HERE,'..','..','art','statues','co_gai_ao_dai.npz'),'/home/user/H/cg.npz') if os.path.exists(p)); d=np.load(f); de(s,('min','#e9dcc0')); K=50.; nk=d['neck'].astype(float); hd=d['head'].astype(float)
    def dat(P): 
        w=np.clip((P[:,2]-(nk[2]-.01))/.07,0,1); w=w*w*(3-2*w); hw=w*(np.hypot(P[:,0]-hd[0],P[:,1]-hd[1])<.36); return P+(P-nk)*(.17*hw)[:,None]
    from scipy.spatial import cKDTree
    aoV=np.concatenate([d['ao_V'],d['quan_V']]).astype(float); aoT=cKDTree(aoV)
    def phan(k,n,m,col,ao=1.,sel=None,he=True):
        V=d[k+'_V'].astype(float); T=d[k+'_T'].astype(int)
        if k=='toc':    # bo hai dum toc roi canh tai
            from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
            l=connected_components(coo_matrix((np.ones(len(T)*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),shape=(len(V),)*2),directed=False)[1]; T=T[np.bincount(l)[l[T[:,0]]]>50]; V[:,0]=np.clip(V[:,0],hd[0]+.0015-.085,hd[0]+.0015+.085)
        if k=='da':     # phan da nam duoi ao: bo han, chi giu mat, co, ban tay, co tay
            q=aoT.query(V)[0]; an=(q<.022)&(V[:,2]<nk[2]+.012); T=T[~an[T].all(1)]
        v,nn,t=_dec(V,T,n,24 if k=='ao' else 0)
        if k=='da': gan=aoT.query(v)[0]<.02; v=v-nn*(.010*gan)[:,None]
        v=dat(v) if he else v
        P=np.stack([v[:,0],v[:,2]+.012,-v[:,1]],1)*K+A([0,7.7,-1.5]); N=np.stack([nn[:,0],nn[:,2],-nn[:,1]],1); C=hx(col) if isinstance(col,str) else col(v)[t]; s.add(m,P[t],N[t],None,C,ao); return v
    V=d['da_V'].astype(float); ec=d['mat_V'].astype(float); ez=ec[:,2].mean(); ex=ec[:,0].mean(); 
    def dacol(v):
        c=np.tile(hx('#eab795'),(len(v),1)); vv=v; g=lambda x,z,r:np.exp(-(((vv[:,0]-x)**2+(vv[:,2]-z)**2)/r**2)); fr=(vv[:,1]<hd[1]-.02); sc_=1.17; mz=nk[2]+(ez-.067-nk[2])*sc_; cx=nk[0]+(ex-nk[0])*sc_; m=(np.exp(-(((vv[:,0]-cx)/.024)**2+((vv[:,2]-mz)/.0085)**2))*fr)[:,None]; c=c*(1-m*.45)+hx('#d9776a')*m*.45
        for sg in(-1,1): m=(g(cx+sg*.052,mz+.035,.022)*fr*.45)[:,None]; c=c*(1-m)+hx('#e08878')*m
        return c
    phan('da',2300,'da_',dacol,.32); 
    # mat, long may ve bang mieng cong om mat
    Vd=dat(V); fr=Vd[(np.abs(Vd[:,0]-hd[0])<.13)&(Vd[:,2]>nk[2]+.03)&(Vd[:,1]<hd[1])]; tr=cKDTree(fr[:,[0,2]]); mt=dat(ec)
    def mat_y(x,z): return fr[tr.query([x,z],k=6)[1]][:,1].min()
    def mieng(L,col,m='da_',off=.002):
        c=A(L).mean(0); Q=[A([x,mat_y(x,z)-off,z]) for x,z in L]; ce=A([c[0],mat_y(*c)-off-.001,c[1]]); f=lambda p:A([p[0],p[2]+.012,-p[1]])*K+A([0,7.7,-1.5]); P=[]
        for i in range(len(Q)): P.append([f(ce),f(Q[i]),f(Q[(i+1)%len(Q)])])
        P=A(P); n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); P[n[:,2]<0]=P[n[:,2]<0][:,::-1]; N=np.zeros_like(P); N[...,2]=1; s.add(m,P,N,None,col,.0)
    for sg in(-1,1):
        q=mt[(mt[:,0]-mt[:,0].mean())*sg>0]; x,z=q[:,0].mean(),q[:,2].mean(); th=np.linspace(0,2*pi,13)[:-1]
        y0=min(mat_y(x+.02*math.cos(q_),z+.011*math.sin(q_)) for q_ in th)-.0035
        f=lambda X,Y,Z:A([X,Z+.012,-Y])*K+A([0,7.7,-1.5])
        def dia(cx_,cz_,rx,rzt,rzd,lui,col,cong=0.):
            R=[f(cx_+rx*math.cos(q_),y0-lui+cong*math.cos(q_)**2,cz_+(rzt if math.sin(q_)>0 else rzd)*math.sin(q_)) for q_ in th]; c_=f(cx_,y0-lui,cz_); P=[]
            for i in range(len(R)): P.append([c_,R[i],R[(i+1)%len(R)]])
            P=A(P); n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); P[n[:,2]<0]=P[n[:,2]<0][:,::-1]; N=np.zeros_like(P); N[...,2]=1; s.add('da_',P,N,None,col,.0)
        dia(x,z,.0200,.0084,.0066,0.,'#fbf7f0',.006); dia(x-.0005,z+.0006,.0093,.0082,.0076,.0012,'#2a1810'); dia(x-.0042,z+.0036,.0025,.0025,.0025,.0022,'#ffffff')
        mi=lambda u:z+.0012+.0078*math.sin(pi*min(1,u*.93+.03))+.0045*u*u
        mieng([(x+sg*(-.0205+.0455*u),mi(u)+e) for u,e in [(k/6,0) for k in range(7)]+[(k/6,.0042*(1-.3*abs(k/6-.6))) for k in range(6,-1,-1)]],'#1a0f0a',off=.006)
        mieng([(x+sg*(-.018+.043*u),z+.0290+.0066*math.sin(pi*min(1,u*.85+.12))-.0035*u*u+e) for u,e in [(k/5,0) for k in range(6)]+[(k/5,.0036*(1-k/6)) for k in range(5,-1,-1)]],'#3a261c',off=.003)
    cx=nk[0]+(ex-nk[0])*1.17; mz=nk[2]+(ez-.067-nk[2])*1.17     # moi: moi tren hinh cung, moi duoi day hon, khoe moi nhech
    cu=lambda w:.0095*(abs(w)/.024)**2; kk=[k*.024/6 for k in range(-6,7)]; tv=lambda w:max(0,1-(w/.024)**2)
    mieng([(cx+w,mz+cu(w)) for w in kk]+[(cx+w,mz+cu(w)+.0062*tv(w)**.7-.0018*max(0,1-abs(w)/.006)) for w in kk[::-1]],'#c4494b',off=.0032)
    mieng([(cx+w,mz+cu(w)) for w in kk]+[(cx+w,mz+cu(w)-.0074*tv(w)**.6) for w in kk[::-1]],'#d35f5c',off=.0032)
    mieng([(cx+w*1.06,mz+cu(w)-.0006) for w in kk]+[(cx+w*1.06,mz+cu(w)+.0011) for w in kk[::-1]],'#7a2326',off=.0042)
    phan('toc',1700,'toc','#1b1310',.7); phan('giay',300,'min','#e8c8b0'); phan('quan',420,'min','#fbf8f0',.5); va=phan('ao',2300,'nclua',NC,.5)
    phan('non',900,'min','#ecd6a2',.8); phan('nep',480,'min','#a8743a',.6); phan('cuong',460,'min','#3f8a3c'); phan('nhuy',120,'min','#f0c040'); 
    zs=d['sen_V'][:,2]; phan('sen',1900,'min',lambda v:hx('#f7c3d3')*(1-(u:=np.clip((v[:,1]*0+v[:,2]-v[:,2].min())/(np.ptp(v[:,2])),0,1)[:,None]))+hx('#e35d8c')*u,.6)
    # hoa sen theu tren ta truoc
    fa=va[va[:,1]<-.05]; ta=cKDTree(fa[:,[0,2]])
    def theu(x,z,R,col,m='min'):
        for a,L,w in((0,1.,.34),(.5,.92,.30),(-.5,.92,.30),(1.0,.78,.26),(-1.0,.78,.26)):
            pts=[(0,0),(w*.8*L,L*.45),(0,L),(-w*.8*L,L*.45)]; P=[]
            for u,v in pts: X=x+R*(u*math.cos(a)+v*math.sin(a)); Z=z+R*(-u*math.sin(a)+v*math.cos(a)); y=fa[ta.query([X,Z],k=5)[1]][:,1].min()-.0045; P.append(A([X,Z+.012,-y])*K+A([0,7.7,-1.5]))
            s.quad(m,*P,col,99,ao=.0)
    cx=fa[(fa[:,2]<.5)][:,0].mean(); theu(cx-.02,.27,.075,'#fdf6e6'); theu(cx+.055,.40,.050,'#fdf6e6'); theu(cx-.07,.46,.036,'#fdf6e6'); [theu(cx+.02+dx,.60+dz,.026,'#fdf6e6') for dx,dz in((0,0),)]
def thuyen(s):
    """thuyen buom canh doi kieu Ha Long: than vo dua ghep van, mat thuyen, mui khum, hai buom nep, song vo mui"""
    de(s); r=np.random.default_rng(2); n=25; a=np.linspace(0,2*pi,n)
    R_=[0,8,15,20,22.4]; P=np.stack([np.stack([q*np.cos(a),9.0+.7*np.sin(3*a+q*.4)*(q/22)+.5*np.sin(5*a-q*.7)*(q/22)-(q>21)*1.4,q*np.sin(a)],1) for q in R_],1); C=np.where((np.arange(5)>=3)[None,:,None],hx('#a8dde0'),hx('#3f9db3'))*np.ones((n,5,1)); s.grid('nuocf',P,C,P[...,[0,2]],smooth=True)
    # than: 13 mat cat
    m=15; u=np.linspace(-1,1,m); hw=9.6*(1-np.abs(u)**2.5)**.72+.35; sh=12.2+7.5*np.abs(u)**2.3+1.6*np.clip(-u,0,1)**2; kl=8.6+6.2*np.abs(u)**3.2; X=u*28; prof=[(1.0,1.),(1.02,.72),(.92,.42),(.62,.14),(0,0)]
    side=lambda sg:np.stack([np.stack([X*(1-.05*(1-v)),kl+(sh-kl)*v,sg*hw*w],1) for w,v in prof],1)
    for sg in(-1,1): 
        Q=side(sg); U=np.stack([Q[...,0],-Q[...,1]*1.3],2); s.grid('gof',Q,np.where((np.arange(5)<2)[None,:,None],hx('#a4683a'),hx('#7a4726'))*np.ones(Q.shape),U,smooth=True,flip=sg<0)
    # man thuyen vang + dam ngang
    for sg in(-1,1):
        s.tube('vang',np.stack([X,sh+.25,sg*hw],1),.55,V_,6); s.tube('go',np.stack([X[1:-1],(sh*.62+kl*.38)[1:-1],sg*hw[1:-1]*1.03],1),.42,'#7a4a28',5)
        s.lathe('min',[(2.1,0),(2.1,.3),(0,.7)],0,0,0,12,'#fdfaf0') if 0 else None
        for rr,c,o in((1.75,'#fdfaf0',.25),(1.05,'#17120e',.55),(.35,'#ffffff',.8)):
            q=np.linspace(0,2*pi,13)[:-1]; ux=20.6; hz=np.interp(ux/28,u,hw)*1.0; ang=math.degrees(math.atan2(np.interp((ux-3)/28,u,hw)-np.interp((ux+3)/28,u,hw),6)); 
            with s.at(ux,15.0,sg*(hz+.1),(ang if sg>0 else -ang)): s.poly_z('min',[(1.25*rr*math.cos(t)*(1.2 if rr>1.5 else 1),rr*math.sin(t)*.8) for t in q],o*sg,c,sg)
    dk=np.stack([np.stack([X[1:-1],(sh-1.5)[1:-1],k*hw[1:-1]*.96],1) for k in(-1,0,1)],1); s.grid('go',dk,'#b98652',np.stack([dk[...,0],dk[...,2]],2)*A([1,1.6]),flip=True)
    # mui khum + cua + vat dung
    aa=np.linspace(0,pi,11); xs=np.linspace(-19,-7,4); Q=np.stack([np.stack([aa*0+x,13.4+6.2*np.sin(aa)**.9,6.4*np.cos(aa)],1) for x in xs]); s.grid('tranhf',Q,'#d9b877',np.stack([Q[...,0],np.broadcast_to(aa*6,Q.shape[:2])],2),smooth=True,flip=True); s.grid('go',Q*A([.99,.97,.96])+A([0,.3,0]),'#5a3a22',None,smooth=True); [s.tube('go',Q[i]+A([0,.12,0]),.45,'#7a4e2a',5) for i in(0,1,2,3)]
    s.box('go',3,12.2,0,4,2.4,4,'#8a5a34'); s.lathe('min',[(1.3,0),(1.8,1.2),(1.5,2.6),(1.0,3),(0,2.8)],9.5,12.2,2.4,10,'#a85a34'); s.lathe('min',[(1.0,0),(1.4,1),(1.1,2),(0,2)],10.2,12.2,-2.2,10,'#8a4a2c'); s.box('go',-24.4,15,0,.9,9,.9,'#6b4426'); s.quad('go',(-27,8,.2),(-24.6,8,.2),(-24.6,19,.2),(-27.6,18,.2),'#7a4e2a',99,both=True); s.bar('go',(-25,22.6,0),(-18,20.5,0),.6,'#7a4e2a')
    # cot va buom nep
    def buom(x,h,w,z0,ph,cl='#ffffff'):
        s.tube('go',[(x,11,0),(x+.6,z0+h*.6,0),(x+.8,z0+h+3,0)],[1.0,.8,.35],'#6b4426',8); nr=8; nc=9; G_=[]
        for j in range(nr):
            q=j/(nr-1); z=z0+q*h; back=x-w*(.70-.26*q**1.5); front=x+w*(.34-.26*q**1.4); uu=np.linspace(0,1,nc); G_.append(np.stack([back+(front-back)*uu,z+uu*0+(1-uu)*5.*q**1.2*(h/60)*1.6,1.3+5.0*np.sin(pi*uu)**.8*(1-.35*q)+.25*np.sin(j*pi)],1))
        G_=A(G_); B=[]
        for j in range(nr-1):
            for k in(0,.5): t=k; g=G_[j]*(1-t)+G_[j+1]*t; g=g+A([0,0,1.0*math.sin(pi*t)])*np.sin(pi*np.linspace(0,1,nc))[:,None]; B.append(g)
        B.append(G_[-1]); B=A(B).transpose(1,0,2); C=hx(cl)*np.linspace(.90,1.04,B.shape[1])[None,:,None]*np.ones(B.shape[:2]+(1,)); U=np.stack([B[...,1]*.8,B[...,0]*.8],2); s.grid('ncvai',B,C,U,smooth=True,ao=.6); s.grid('ncvai',B-A([0,0,.18]),C*.93,U,smooth=True,flip=True,ao=.6)
        for j in range(nr): s.tube('go',G_[j]+A([0,0,.45]),.42 if j else .6,'#8a5a30',5)
        for z_ in(1,): s.tube('go',[(x+.8,z0+h+2.4,0),(-26 if x<5 else x-14,17,0)],.13,'#5a4632',3,cap=False); 
        # co duoi nheo mau nguoi choi
        u=np.linspace(0,1,7); F=np.stack([np.stack([x+.9+u*12,z0+h+2.6+k*(1-u*.9)*2.2+np.sin(u*6+ph)*.5,np.sin(u*7+ph)*1.0*u],1) for k in(-1,1)],1); s.grid('nc',F,NC,None,smooth=True); s.grid('nc',F,NC,None,smooth=True,flip=True); s.lathe('vang',[(0,0),(.9,.8),(0,1.8)],x+.8,z0+h+4.6,0,8,V_)
    buom(-2.5,48,25,22,0.); buom(17.,33,16,23,1.4)
    s.tube('go',[(24,17.6,0),(33,23,0)],[.6,.25],'#6b4426',6); s.tube('go',[(33,23,0),(17.9,57,0)],.12,'#5a4632',3,cap=False); s.lathe('denf',[(.7,0),(1.5,.8),(1.6,2),(.8,3),(0,3.1)],-26.2,24.6,0,10,'#ffdf9a',ao=0.); s.tube('vang',[(-26.2,22,0),(-26.2,24.6,0)],.25,V_,5)
def trong(s):
    """trong dong Dong Son: tang phinh, than that, chan choai, mat trong sao 14 canh, vanh chim Lac, bon coc, hai doi quai"""
    de(s); W=360
    def mattrong(d,W,H):
        c=W/2; e=lambda r,**k:d.ellipse((c-r*c,c-r*c,c+r*c,c+r*c),**k); w=max(2,int(W*.006)); e(1,fill='#8a6a34'); e(.985,fill='#c79a4c'); 
        for r in(.95,.90,.74,.70,.52,.48,.36,.33): e(r,outline='#5f4520',width=w)
        for r0,r1,n in((.905,.945,64),(.705,.735,52),(.485,.515,40),(.335,.355,30)):
            for i in range(n): t=2*pi*i/n; d.line((c+r0*c*math.cos(t),c+r0*c*math.sin(t),c+r1*c*math.cos(t+.03),c+r1*c*math.sin(t+.03)),fill='#5f4520',width=w)
        for i in range(12):      # chim Lac bay nguoc chieu kim dong ho
            t=2*pi*i/12; ca,sa=math.cos(t),math.sin(t); f=lambda x,y:(c+c*((.82+y)*ca-x*sa),c+c*((.82+y)*sa+x*ca)); d.polygon([f(-.13,.005),f(-.05,.022),f(.02,.02),f(.055,.03),f(.12,.012),f(.055,.012),f(.02,-.012),f(-.04,-.012)],fill='#5a3f1a'); d.polygon([f(-.03,.01),f(.03,.01),f(-.01,.068),f(-.045,.05)],fill='#5a3f1a'); d.polygon([f(-.02,-.005),f(.02,-.005),f(-.02,-.055),f(-.05,-.04)],fill='#5a3f1a'); d.line([f(-.13,.005),f(-.17,-.012)],fill='#5a3f1a',width=w)
        for i in range(24):
            t=2*pi*i/24; r=.60; x,y=c+r*c*math.cos(t),c+r*c*math.sin(t); d.ellipse((x-.030*c,y-.030*c,x+.030*c,y+.030*c),outline='#5a3f1a',width=w); d.ellipse((x-.01*c,y-.01*c,x+.01*c,y+.01*c),fill='#5a3f1a')
        p=[(c+c*(.31 if i%2==0 else .115)*math.sin(i*pi/14),c-c*(.31 if i%2==0 else .115)*math.cos(i*pi/14)) for i in range(28)]; e(.325,fill='#a47a36'); d.polygon(p,fill='#f3d488',outline='#6a4d20'); e(.10,fill='#f8e0a0'); e(.05,fill='#c79a4c')
    def tang(d,W,H):
        d.rectangle((0,0,W,H),fill='#ffffff'); K='#8f8f8f'
        for y in(.06,.14,.86,.94): d.line((0,H*y,W,H*y),fill=K,width=max(2,int(H*.022)))
        for i in range(48): d.line((W*i/48,H*.07,W*(i+.5)/48,H*.13),fill=K,width=max(2,int(H*.02))); d.line((W*i/48,H*.87,W*(i+.5)/48,H*.93),fill=K,width=max(2,int(H*.02)))
        for i in range(4):       # thuyen nguoi
            x=W*(i+.5)/4; h=H*.22; y=H*.66; w=W*.105; d.polygon([(x-w,y-h*.55),(x-w*.75,y),(x+w*.7,y),(x+w,y-h*.75),(x+w*.72,y+h*.42),(x-w*.72,y+h*.42)],fill=K)
            for j in range(4): xx=x-w*.5+j*w*.34; d.line((xx,y,xx,y-H*.26),fill=K,width=max(3,int(W*.006))); d.ellipse((xx-W*.007,y-H*.34,xx+W*.007,y-H*.25),fill=K); d.line((xx,y-H*.33,xx-W*.014,y-H*.44),fill=K,width=max(3,int(W*.005))); d.line((xx-W*.01,y-H*.15,xx+W*.02,y+h*.2),fill=K,width=max(2,int(W*.004)))
    def than(d,W,H):
        d.rectangle((0,0,W,H),fill='#ffffff'); K='#8f8f8f'
        for i in range(8):
            x=W*i/8; [d.line((x+W*k,0,x+W*k,H),fill=K,width=max(2,int(W*.004))) for k in(.0,.016,.032)]; q=x+W*.076; r=H*.30; d.ellipse((q-r*.7,H*.5-r,q+r*.7,H*.5+r),outline=K,width=max(3,int(W*.006))); d.ellipse((q-r*.35,H*.5-r*.5,q+r*.35,H*.5+r*.5),outline=K,width=max(3,int(W*.005)))
        for y in(.05,.95): d.line((0,H*y,W,H*y),fill=K,width=max(2,int(H*.04)))
    s.cell('mat',48,48,mattrong,7.5); s.cell('tang',60,12,tang,8); s.cell('than',60,14,than,7)
    N=40; a=np.linspace(0,2*pi,N+1); y0=7.7; k=1.0
    def vong(prof,cell,m='nct',rep=2):
        L=np.concatenate([[0],np.cumsum([math.hypot(b[0]-a_[0],b[1]-a_[1]) for a_,b in zip(prof,prof[1:])])]); u0,v0,u1,v1=s.uv(cell); t=(np.arange(N+1)*rep/N); 
        for i in range(N): 
            q0,q1=a[i],a[i+1]; f=(i*rep/N)%1; g=f+rep/N; Q=np.stack([np.stack([[r*math.sin(q),y0+h,r*math.cos(q)] for r,h in prof]) for q in(q0,q1)]); U=np.stack([np.stack([[u0+(u1-u0)*z,v1+(v0-v1)*l/L[-1]] for l in L]) for z in(f,g)]); dr=np.gradient(A(prof),axis=0); nn=np.stack([np.stack([[dy*math.sin(q),-dx,dy*math.cos(q)] for dx,dy in dr]) for q in(q0,q1)]); s.grid(m,Q,NC,U,N=nrm(nn))
    s.lathe('nc',[(21.6,0),(22.2,1.2),(21.8,3),(20.6,6)],0,y0,0,N,NC); vong([(20.6,6),(18.6,10.5),(16.8,15),(16.0,19)],'than'); s.lathe('vang',[(16.0,19),(16.7,19.5),(16.7,20.5),(16.0,21)],0,y0,0,N,V_); s.lathe('nc',[(16.0,21),(16.1,25)],0,y0,0,N,NC); vong([(16.1,25),(16.6,28),(18.6,31)],'than'); s.lathe('vang',[(18.6,31),(19.6,31.2),(19.8,32)],0,y0,0,N,V_); vong([(19.8,32),(22.6,35),(23.6,38.5),(23.4,42),(22.4,44.6)],'tang'); s.lathe('nc',[(22.4,44.6),(22.2,46)],0,y0,0,N,NC); s.lathe('vang',[(22.2,46),(25.4,46.2),(25.9,46.9),(25.6,47.8),(25.0,48.0)],0,y0,0,N,V_)
    u0,v0,u1,v1=s.uv('mat'); r=25.; rr=np.linspace(0,1,4); Q=np.stack([np.stack([[r*q*math.sin(t),y0+48.0+.35*(1-q*q),r*q*math.cos(t)] for q in rr]) for t in a]); U=np.stack([np.stack([[(u0+u1)/2+(u1-u0)/2*q*math.sin(t),(v0+v1)/2+(v1-v0)/2*q*math.cos(t)] for q in rr]) for t in a]); s.grid('atd',Q,'#ffffff',U,smooth=False,flip=True,ao=.4)
    p=[(math.sin(i*pi/14)*(7.6 if i%2==0 else 2.9),math.cos(i*pi/14)*(7.6 if i%2==0 else 2.9)) for i in range(28)]
    for i in range(28): b,c=p[i],p[(i+1)%28]; P=A([[(0,y0+50.0,0),(b[0],y0+48.42,b[1]),(c[0],y0+48.42,c[1])]]); n_=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); P=P if n_[0,1]>0 else P[:,::-1]; n_=nrm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])); s.add('vang',P,np.repeat(n_[:,None],3,1),None,'#f0cd78',.3)
    for i in range(4):   # coc
        t=pi/4+i*pi/2
        with s.at(22.6*math.sin(t),y0+48,22.6*math.cos(t),math.degrees(t)+90):
            s.blob('vang',0,1.7,0,2.7,V_,i,.62,2,.05); s.blob('vang',0,2.6,2.2,1.7,V_,i+5,.72,2,.04); [s.blob('vang',sg*.9,3.7,2.5,.55,'#f0cd78',1,1,1,0) for sg in(-1,1)]; [s.tube('vang',[(sg*1.8,1.6,-1),(sg*3.2,1.3,-.2),(sg*2.6,.1,-1.6)],[.75,.6,.45],V_,6) for sg in(-1,1)]; [s.tube('vang',[(sg*1.2,1.8,2.2),(sg*2.2,.9,2.8),(sg*2.1,.1,3.6)],[.5,.42,.35],V_,6) for sg in(-1,1)]
    for sg in(-1,1):
        for dz in(-3.,3.): t=np.linspace(0,1,8); s.tube('vang',np.stack([sg*(21.6+4.8*np.sin(pi*t)**.8-5.2*t),y0+38-15.4*t,dz+0*t],1),1.05,V_,8,cap=False); [s.tube('dong',[(sg*(21.6+4.8*math.sin(pi*q)**.8-5.2*q)+0,y0+38-15.4*q-.35,dz),(sg*(21.6+4.8*math.sin(pi*q)**.8-5.2*q),y0+38-15.4*q+.35,dz)],1.25,'#a8763a',8) for q in(.3,.5,.7)]
def den_long(s):
    """den long Hoi An: than lua xep nep tren nan tre, mam go tien, tua, treo tren gia go cham, den nho ben canh"""
    de(s,('go','#8a5a34')); G_='#6b3f22'; y0=7.7
    s.loft('go',s.rect(13,8,1.4),[(0,0),(0,1.2),(-1,1.8),(-1,3)],G_,0,y0,-13.6,cap=True,sub=99)
    t=np.linspace(0,1,15); P=np.stack([0*t,y0+3+74*np.minimum(1,t*1.32)-0*t+np.where(t>.757,3.2*np.sin((t-.757)/.243*pi*.5),0),-13.6+np.where(t>.62,(np.clip((t-.62)/.38,0,1))**1.6*15.2,1.6*np.sin(t/.62*pi))],1); s.tube('go',P,np.interp(t,[0,.1,.6,1],[2.1,1.6,1.35,.85]),G_,10); 
    a=np.linspace(0,3.6*pi,22); s.tube('go',np.stack([0*a,y0+77.5+ (4.2-.33*a)*np.sin(a+.4)*.9,3.2+(4.2-.33*a)*np.cos(a+.4)*.9],1),np.linspace(.85,.3,22),G_,6)
    s.tube('go',[(0,y0+50,-12.6),(0,y0+58,-9.5),(0,y0+67,-9.2)],[.9,.7,.5],G_,6); [s.lathe('vang',[(2.0,0),(2.2,.6),(2.0,1.2)],0,y0+q,-13.6+1.6*math.sin((q-3)/74/1.32/.62*pi),12,V_) for q in(8,40)]
    def den1(x,y,z,R,H,nb,lon=True):
        with s.at(x,y,z):
            N=nb*4; q=np.linspace(0,2*pi,N+1); v=np.linspace(0,1,13); r0=.30; rad=R*(r0+(1-r0)*np.sin(pi*(v*.94+.03))**.72); hh=H*v; X=[]
            for i,t_ in enumerate(q): f=1-.075*abs(math.cos(t_*nb/2))**3; X.append(np.stack([rad*f*math.sin(t_),hh,rad*f*math.cos(t_)],1))
            X=A(X); g=(np.cos(q*nb/2)**2)[:,None,None]; C=np.clip(hx('#ffffff')*(1.0-.20*g),0,1)*np.ones(X.shape); s.grid('nclong',X,C,None,smooth=True,flip=False,ao=.55)
            for i in range(nb): t_=2*pi*(i+.5)/nb; s.tube('vang',np.stack([rad*1.012*math.sin(t_),hh,rad*1.012*math.cos(t_)],1),.22*R/20,V_,4,cap=False)
            for y_,sg in((0,-1),(H,1)):
                b=[(R*r0*1.22,0),(R*r0*1.26,.8*R/20),(R*r0*1.05,1.6*R/20),(R*r0*1.1,2.2*R/20),(R*r0*.6,3.4*R/20),(0,3.6*R/20)]; b=b if sg>0 else [(r_,-h_) for r_,h_ in b][::-1]; s.lathe('go',b,0,y_,0,20,'#7a4526'); s.lathe('vang',[(R*r0*1.27,-.35*R/20),(R*r0*1.33,0),(R*r0*1.27,.35*R/20)],0,y_+sg*.9*R/20,0,20,V_)
            k=R/20; s.tube('vang',[(0,H+3.4*k,0),(0,H+7.5*k,0)],.32*k,V_,5); s.lathe('vang',[(0,0),(1.5,1.2),(1.7,2.4),(0,3.8)],0,H+4.2*k,0,10,V_) if lon else None
            s.lathe('vang',[(0,-6.8*k),(1.9*k,-5.6*k),(2.1*k,-4.6*k),(0,-3.2*k)],0,0,0,10,V_); n=18
            Z=np.stack([np.stack([[r_*(1+.16*(j%2))*math.sin(2*pi*j/n),h_*k,r_*(1+.16*(j%2))*math.cos(2*pi*j/n)] for r_,h_ in((.9*k,-6.4),(1.9*k,-9),(2.5*k,-14.5),(2.9*k,-20))]) for j in range(n+1)]); s.grid('min',Z,'#c8281e',None,smooth=True,flip=True); s.poly('min',[(Z[j,3,0],Z[j,3,2]) for j in range(n)],-20*k,'#8a1a14',up=False)
    den1(0,y0+28.,1.6,20.5,36,12); s.tube('vang',[(0,y0+70,1.6),(0,y0+77,1.7)],.3,V_,5)
    # den nho dat tren de + hoa sen
    with s.at(-15,y0,12,0): s.lathe('go',[(3.4,0),(3.4,.8),(2.2,1.2)],0,0,0,14,G_); s.lathe('denf',[(2.0,0),(3.0,1.8),(3.2,4),(2.6,6.2),(1.6,7.2)],0,1.2,0,14,'#ffd98a',ao=0.); s.lathe('go',[(1.9,0),(2.1,.8),(.6,1.6),(0,2.4)],0,8.4,0,14,G_); [s.tube('go',np.stack([[r_*1.02*math.sin(t_),1.2+h_,r_*1.02*math.cos(t_)] for r_,h_ in((2.0,0),(3.0,1.8),(3.2,4),(2.6,6.2),(1.6,7.2))]),.16,G_,4,cap=False) for t_ in np.arange(7)*2*pi/7]
    with s.at(15,y0,12,20):
        for m_,r1,h1,e in((8,5.2,2.2,.5),(8,4.0,3.8,.1),(5,2.6,5.0,.3)):
            for j in range(m_):
                t_=360*(j+e)/m_; u=np.linspace(0,1,4); w=1.75*np.sin(np.clip(u*.86+.14,0,1)*pi)**.8; Q=np.stack([np.stack([v_*w,h1*u**1.4,r1*np.sin(u*1.3)],1) for v_ in(-1,-.0,1)])
                with s.at(0,.2,0,t_): s.grid('min',Q,hx('#f6d5df')*(1-u[None,:,None])+hx('#e87aa0')*u[None,:,None]*np.ones((3,4,1)),None,smooth=True,ao=.5); s.grid('min',Q,'#e896b2',None,smooth=True,flip=True,ao=.4)
        s.lathe('min',[(1.2,0),(1.5,2.2),(0,2.4)],0,.3,0,10,'#e8c040')
def poly_z(s,m,pts,z,col,sg=1):
    p=[A(q,float) for q in pts]; c=sum(p)/len(p); P=A([[(c[0],c[1],z),(p[i][0],p[i][1],z),(p[(i+1)%len(p)][0],p[(i+1)%len(p)][1],z)] for i in range(len(p))]); n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])[:,2]; P[n*sg<0]=P[n*sg<0][:,::-1]; N=np.zeros_like(P); N[...,2]=sg; s.add(m,P,N,None,col,.0)
S.poly_z=poly_z
MAT.update({'nuocf':('nuoc','nuoc_n',30,.24,0,''),'tranhf':('tranh','tranh_n',12,.9,0,''),'gof':('go','go_n',18,.5,0,''),'nct':('@at',None,1,.36,.45,''),'atd':('@at',None,1,.34,.55,''),'nclong':(None,None,1,.42,0,''),'denf':(None,None,1,.5,0,'glow')})
NCM=('nc','ncgo','ncvai','nclua','nct','nclong')
def ghep(files,out,names):
    """gop nhieu glb v3 thanh mot, moi tep thanh mot nut; dung chung anh giong nhau"""
    J=None; B=bytearray(); im={}
    for f,nm in zip(files,names):
        d=open(f,'rb').read(); n=struct.unpack('<I',d[12:16])[0]; K=json.loads(d[20:20+n]); b=d[28+n:]
        if J is None: J={**K,'nodes':[],'meshes':[],'materials':[],'accessors':[],'bufferViews':[],'textures':[],'images':[],'scenes':[{'nodes':[]}]}
        bv={}; 
        def cb(i):
            if i not in bv:
                v=dict(K['bufferViews'][i]); q=b[v['byteOffset']:v['byteOffset']+v['byteLength']]
                while len(B)%4: B.append(0)
                v['byteOffset']=len(B); B.extend(q); J['bufferViews'].append(v); bv[i]=len(J['bufferViews'])-1
            return bv[i]
        tx={}
        for i,t in enumerate(K['textures']):
            g=K['images'][t['extensions']['EXT_texture_webp']['source']]; v=K['bufferViews'][g['bufferView']]; q=b[v['byteOffset']:v['byteOffset']+v['byteLength']]; key=(q,t['sampler'])
            if key not in im: J['images'].append({**g,'bufferView':cb(g['bufferView'])}); J['textures'].append({'sampler':t['sampler'],'extensions':{'EXT_texture_webp':{'source':len(J['images'])-1}}}); im[key]=len(J['textures'])-1
            tx[i]=im[key]
        ma={}
        for i,m in enumerate(K['materials']):
            m=json.loads(json.dumps(m)); 
            for t in(m['pbrMetallicRoughness'].get('baseColorTexture'),m.get('normalTexture')):
                if t: t['index']=tx[t['index']]
            k=json.dumps(m,sort_keys=True); e=next((j for j,x in enumerate(J['materials']) if json.dumps(x,sort_keys=True)==k),None)
            if e is None: J['materials'].append(m); e=len(J['materials'])-1
            ma[i]=e
        ac=len(J['accessors']); J['accessors']+=[{**a,'bufferView':cb(a['bufferView'])} for a in K['accessors']]; me=len(J['meshes'])
        for m in K['meshes']: J['meshes'].append({'name':nm+'_'+m['name'],'primitives':[{'attributes':{k:v+ac for k,v in p['attributes'].items()},'indices':p['indices']+ac,'material':ma[p['material']]} for p in m['primitives']]})
        ch=[]
        for o in K['nodes']:
            if 'mesh' in o: J['nodes'].append({**o,'mesh':o['mesh']+me,'name':nm+'_'+o['name']}); ch.append(len(J['nodes'])-1)
        J['nodes'].append({'name':nm,'children':ch}); J['scenes'][0]['nodes'].append(len(J['nodes'])-1)
    while len(B)%4: B.append(0)
    J['buffers']=[{'byteLength':len(B)}]; js=json.dumps(J,separators=(',',':')).encode(); js+=b' '*(-len(js)%4); open(out,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(B))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(B),0x004E4942)+bytes(B)); print(out,round((28+len(js)+len(B))/1024,1),'KB',len(J['materials']),'vat lieu')
def dung(ds,out,tmp='/tmp/qc'):
    os.makedirs(tmp,exist_ok=True); fs=[]
    for i,(nm,fn) in enumerate(ds):
        def g(s,i=i,fn=fn): s.tienmat='MAT_FIX_V3_'; s.loi=99.; s.sc=9.; s.tenmat={m:f'MAT_TOKEN_{i}_{m.upper()}' for m in NCM}; fn(s)
        build(nm,g,f'{tmp}/{nm}.glb'); fs.append(f'{tmp}/{nm}.glb')
    ghep(fs,out,[n for n,_ in ds])
if __name__=='__main__': dung([('TOKEN_0',co_gai),('TOKEN_1',thuyen),('TOKEN_2',trong),('TOKEN_3',den_long)],sys.argv[1] if len(sys.argv)>1 else 'tokens.glb')
