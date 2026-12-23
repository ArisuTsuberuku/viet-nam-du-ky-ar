"""Tượng dựng từ mẫu quét/điêu khắc có giấy phép CC: Quang Trung (võ tướng), Phật Bà Tây Bổ Đà Sơn."""
from paths import HI, OUT, REPO, WORK
from vnkit import *
SS=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def load(p,n):
    d=np.load(p); V=d['V'].astype(float);T=d['F']; h=np.ptp(V[:,2]); V=(V-[(V[:,0].max()+V[:,0].min())/2,(V[:,1].max()+V[:,1].min())/2,V[:,2].min()])/h
    _,ix,inv=np.unique(np.round(V*3e4).astype(int),axis=0,return_index=True,return_inverse=True); V=V[ix];T=inv.ravel()[T]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
    if len(T)>n: o=decimate(V,T,n,'src'); V,T=from_obj(o); kill(o)
    return V,T
def sheet(P,n,th): m=len(P)//n; F=np.array([(a*n+b,a*n+b+1,(a+1)*n+b+1,(a+1)*n+b) for a in range(m-1) for b in range(n-1)]); return shell(np.asarray(P,float),tri(F),th)
def gl_qt():
    """Quang Trung – Bảo tàng Quang Trung: mũ trụ, tay phải giơ lòng bàn tay, tay trái giữ kiếm, áo choàng."""
    V,T=load(WORK/'prop1.npz',420000)
    # bỏ chùm lông mũ
    k=~((V[:,2]>.935)&((V[:,0]>.022)|(V[:,2]>.965)|(V[:,1]>.03)))&~((V[:,2]>.90)&(V[:,1]>.055)); T=T[k[T].all(1)]; V,T,_=compact(V,T)
    # thu râu
    b=(np.abs(V[:,0])<.026)&(V[:,1]<-.045)&(V[:,2]<.815)&(V[:,2]>.70)
    tip=V[b]; print('râu',b.sum(),tip.min(0) if len(tip) else 0)
    parts=[]; S=1.72
    J={s:(A(s*.112,.0,.742),A(s*.178,.005,.605),A(s*.196,-.012,.512)) for s in(-1,1)}
    tgt={-1:(nrm(A(-.80,-.25,-.52)),nrm(A(-.16,-.40,.90)),None),1:(nrm(A(.52,.18,-.84)),nrm(A(.20,-.55,-.62)),None)}
    X=V.copy()
    for s in(-1,1):
        sh,el,wr=J[s]; ax=s*V[:,0]; bound=np.interp(V[:,2],[.36,.42,.50,.58,.66,.72,.80],[.165,.158,.140,.120,.106,.098,.090]); w1=SS(ax-bound,-.012,.018)*(V[:,2]<.80)*(V[:,2]>.38); w1=np.where(V[:,2]>.70,w1*(1-.55*SS(V[:,2],.70,.79)),w1)
        d=nrm(wr-el); t=(V-el)@d; w2=w1*SS(t,-.035,.045); u,f,_=tgt[s]
        R1=align(el-sh,u); R2=align(R1@d,f)@R1
        if s<0: R2=rot(f,-165)@R2 # lòng bàn tay hướng ra trước
        el2=sh+R1@(el-sh); A1=sh+(V-sh)@R1.T; A2=el2+(V-el)@R2.T
        X=np.where(w1[:,None]>0,V*(1-w1)[:,None]+A1*(w1-w2)[:,None]+A2*w2[:,None],X)
        if s>0: hand=el2+R2@(A(.203,-.004,.462)-el)
    X[b,2]=.815-(.815-X[b,2])*.5
    Xs=smoothv(X,T,3,.4,mask=((np.abs(V[:,0])>.09)&(V[:,2]>.5)&(V[:,2]<.79)).astype(float))
    parts.append(shell(Xs,T,.008)); parts+=[ellipsoid(A(0,.004,.925),A(.040,.046,.030)),ellipsoid(A(0,.004,.957),A(.009,.009,.020))]
    parts.append(tuple([sword(hand*S+A(0,0,.0),nrm(A(.42,.62,-.66)),L=.86,curve=.05)[0]/S,sword(hand*S,nrm(A(.42,.62,-.66)),L=.86,curve=.05)[1]]))
    # áo choàng: từ vai đổ sau lưng, hất nhẹ sang phải tượng
    n=90;m=60;P=[]
    for j in range(m):
        v=j/(m-1); z=.795-.60*v
        for i in range(n):
            u=i/(n-1)*2-1; a=np.radians(108*u*(1-.30*v)); rx=.105+.045*min(1,v*5)**.7+.10*v; ry=.082+.035*min(1,v*4)+.075*v; fo=.012*min(1,v*3)*math.cos(u*15+1.2*math.sin(3*v))+.007*v*math.cos(u*31+2)
            P.append((math.sin(a)*(rx+fo)-.05*v*v,.012+math.cos(a)*(ry+fo),z-.03*math.cos(a)*(1-v)+.018*v*math.cos(u*15)))
    parts.append(sheet(P,n,.010))
    # cổ áo choàng quấn trước ngực
    for dz,r in((0,.017),(-.022,.013)): parts.append(tube([(math.sin(a)*(.094+dz*-.4),.004-math.cos(a)*(.088-dz*.2),.788+dz-.028*math.cos(a)) for a in np.linspace(-2.2,2.2,30)],r,10,flat=.8))
    return [(v*S,f) for v,f in parts]
def dn_ba():
    """Phật Bà Quan Âm chùa Linh Ứng Sơn Trà: đá trắng, mão thấp có búi tóc, áo choàng rộng, tay phải bắt ấn, tay trái nâng tịnh bình đứng."""
    return tn_ba(white=True)
def tn_ba(white=False):
    """Phật Bà Tây Bổ Đà Sơn: mão cao chạm nổi, khăn trùm, tay phải bắt ấn, tay trái cầm tịnh bình dốc xuống."""
    V,T=load(WORK/'prop2.npz',400000); O=V.copy()
    skin=((V[:,2]>.795)&(V[:,2]<.942))|((V[:,1]<-.083)&(V[:,2]>.655)&(V[:,2]<.775))|((V[:,0]>.095)&(V[:,1]<-.012)&(V[:,2]>.555)&(V[:,2]<.66))
    Rz=rot([0,0,1],-43); q=V[(V[:,2]>.85)]; c0=np.r_[(q[:,:2].min(0)+q[:,:2].max(0))/2,0]
    V=(V-c0)@Rz.T
    chest=(V[:,2]>.725)&(V[:,2]<=.80)&(V[:,1]<-.0)&(np.abs(V[:,0])<np.interp(V[:,2],[.725,.80],[.012,.05])); skin|=chest
    k=SS(V[:,2],.775,.83); nk=A(0,.0,.79); V=V+(((V-nk)*A(.86,.86,.88)+nk)-V)*k[:,None]
    hz=lambda z:.79+(z-.79)*.88
    blk=A(.030,.030,.036); cop=A(.62,.27,.13)
    if white: blk=A(.86,.87,.88); cop=A(.90,.90,.90)
    parts=[(shell(V,T,.006),None)]; Cs=[np.r_[np.where(skin[:,None],cop,blk),np.where(skin[:,None],cop,blk)]]; Ps=[parts[0][0]]
    def add(m,c): Ps.append(m); Cs.append(np.tile(c,(len(m[0]),1)))
    h0=V[(V[:,2]>hz(.935))&(V[:,2]<hz(.955))]; hx=(h0[:,0].max()-h0[:,0].min())/2; hy=(h0[:,1].max()-h0[:,1].min())/2; hc=A((h0[:,0].max()+h0[:,0].min())/2,(h0[:,1].max()+h0[:,1].min())/2,0); z0=hz(.948)
    # mão: vành + các cánh lửa chạm nổi, cánh trước cao nhất
    n=220;m=44;P=[]
    leaf=lambda a:np.abs(np.cos(a*3.5))**.55
    for j in range(m):
        t=j/(m-1)
        for i in range(n):
            a=2*np.pi*i/(n-1); d=a-np.pi*1.5; fr=max(0,math.cos(d)); top=.052+.050*float(leaf(d))*(.62+.38*fr)+.032*fr**6; top=(.020+.018*float(leaf(d))+.040*fr**8) if white else top; z=t*top; r=1.06+1.9*z+.10*math.sin(min(1,z/.03)*math.pi)
            re=.0045*math.sin(z*330+2.5*math.cos(7*d))*math.cos(21*d)+.0050*math.cos(7*d+0)*math.sin(t*math.pi)+.003*(t<.12); P.append((hc[0]+(hx*r+re)*math.cos(a),hc[1]+(hy*r+re)*math.sin(a),z0+z))
    add(sheet(P,n,.012),cop); add(ellipsoid(hc+A(0,0,z0+.006),A(hx*1.05,hy*1.05,.040)),blk)
    if white: add(ellipsoid(hc+A(0,.006,z0+.012),A(hx*1.02,hy*1.02,.052)),blk); add(ellipsoid(hc+A(0,.012,z0+.068),A(.021,.021,.026)),blk)
    else: add(lathe([(.001,0),(.030,.0),(.036,.04),(.030,.075),(.018,.10),(.001,.112)],hc+A(0,.005,z0+.02)),cop)
    fy=hc[1]-hy*1.24
    for c,r in((A(0,0,.060),A(.0085,.008,.011)),(A(0,0,.078),A(.0055,.006,.0065)),(A(0,-.001,.047),A(.016,.009,.006)),(A(0,-.002,.038),A(.019,.010,.004))): add(ellipsoid(hc*A(1,0,0)+A(0,fy-.004,z0)+c,r),cop)
    for i in range(26): a=2*np.pi*i/26; add(ellipsoid(hc+A(hx*1.12*math.cos(a),hy*1.12*math.sin(a),z0+.008),A(.0055,.0055,.0055)),cop)
    # khăn trùm rủ từ mão xuống vai
    n=70;m=40;P=[]
    for j in range(m):
        v=j/(m-1); z=z0+.012-v*.235
        for i in range(n):
            u=i/(n-1)*2-1; a=np.radians(98*u); w=.004*math.cos(u*22)*min(1,v*3); P.append((hc[0]+math.sin(a)*(hx*1.10+.040*v**1.6+w),hc[1]+math.cos(a)*(hy*1.10+.022*v+w)+.012*v,z))
    add(sheet(P,n,.010),blk)
    # chuỗi anh lạc trước ngực
    tr=cKDTree(V[:,[0,2]]); 
    def on(x,z): i=tr.query_ball_point((x,z),.007); q=V[i]; q=q[(q[:,1]<.02)&(q[:,1]>-.115)]; return A(x,(np.median(np.sort(q[:,1])[:max(1,len(q)//3)]) if len(q) else -.06)-.002,z)
    for zt,w,sg,r in((.742,.040,.018,.0042),(.722,.046,.020,.0040),(.700,.046,.026,.0040)):
        for x in np.linspace(-w,w,17): add(ellipsoid(on(x,zt-sg*(1-(x/w)**2)),A(r,r,r),nu=10,nv=7),cop)
    for x,z in((0,.690),(-.018,.692),(.018,.692),(-.034,.700),(.034,.700)): add(ellipsoid(on(x,z-.014),A(.0055,.005,.010),nu=12,nv=8),cop)
    for x,z in((0,.713),(-.02,.717),(.02,.717)): add(ellipsoid(on(x,z),A(.009,.005,.008),nu=12,nv=8),cop)
    # tịnh bình dốc xuống trong tay trái
    b=(A(.150,-.070,.0)-c0)@Rz.T
    if white: add(lathe([(.001,.590),(.013,.591),(.012,.598),(.022,.618),(.024,.636),(.015,.660),(.0075,.676),(.0070,.694),(.0125,.703),(.0125,.707),(.001,.706)],A(b[0],b[1],0)),cop)
    else: add(lathe([(.001,.665),(.012,.664),(.017,.650),(.019,.628),(.013,.600),(.0072,.570),(.0068,.520),(.0085,.500),(.0125,.492),(.001,.491)],A(b[0],b[1],0)),cop)
    if white:                                 # thân áo rộng hơn, giữ nguyên bề ngang khuôn mặt
        Ps=[(v*np.c_[1+.24*(1-SS(v[:,2],.755,.80)),np.ones(len(v)),np.ones(len(v))],f) for v,f in Ps]
    S=1.75; return [(v*S,f) for v,f in Ps],np.concatenate(Cs)
def paint(parts,cols,V): _,i=cKDTree(np.concatenate([p[0] for p in parts])).query(V); return cols[i]
if __name__=='__main__':
    import sys
    for nm in sys.argv[1:]:
        clear(); g=mat('g',(.72,.70,.65)); r=globals()[nm](); parts,cols=r if isinstance(r,tuple) else (r,None); V,T=fuse(parts,vox=.0034); kw={}
        if cols is not None: kw['C']=paint(parts,cols,V).astype(np.float32)
        np.savez(HI/f'{nm}.npz',V=V.astype(np.float32),T=T.astype(np.int32),**kw); o=bigmesh('hi',V,T); o.data.materials.append(g)
        if kw:
            ca=o.data.color_attributes.new('c','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.c_[kw['C'],np.ones(len(V))].astype(np.float32).ravel()); vc=g.node_tree.nodes.new('ShaderNodeVertexColor'); vc.layer_name='c'; b=g.node_tree.nodes['Principled BSDF']; g.node_tree.links.new(vc.outputs[0],b.inputs[0]); b.inputs['Metallic'].default_value=.4; b.inputs['Roughness'].default_value=.4
        render(f'{WORK}/f_{nm}.jpg',tuple((V.min(0)+V.max(0))/2),2.1,views=((0,5),(-40,10),(90,5),(180,5)),res=1000,cols=2,samples=12); print('OK',nm)
