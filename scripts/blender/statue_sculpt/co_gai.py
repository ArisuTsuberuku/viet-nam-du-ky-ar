"""Quân cờ cô gái áo dài: cơ thể MakeHuman (CC0) + áo dài may và mô phỏng vải, giữ từng phần riêng để tô vật liệu.
python co_gai.py <ra.npz>"""
from paths import WORK
import sys
from figs import *
def co_gai():
    P={'uarm.R':(-.40,-.12,-1),'larm.R':(.30,-.92,-.02),'hand.R':((.55,-.75,.15),(.2,.4,.9)),'grip.R':.75,
       'uarm.L':(.94,-.26,.02),'larm.L':(-.52,-.30,1),'hand.L':((-.25,-.10,1),(-.3,.9,.2)),'grip.L':.30,
       'spine':(-3,3,6),'head':(2,-7,-8),'uleg.R':(-.045,.0,-1),'lleg.R':(-.01,.06,-1),'uleg.L':(.075,-.05,-1),'lleg.L':(.03,.09,-1)}
    h=Human('female','young','averagemuscle','minweight' if 0 else 'averageweight',.95); M=marks(h)
    tr=g_trousers(h,hem=.045,ease0=.010,ease1=.055); sk=g_skirt(h,.17,top=M['waist']+.03,flare=.17,pleats=0,ease=.012,m=40); ja=g_jacket(h,down=.0,ease=.007,sleeve=.006,bottom=M['waist']-.045)
    # xe ta hai ben: khe hep o hong, rong dan xuong gau
    c=sk.V[sk.F].mean(1); a=np.degrees(np.arctan2(c[:,0]-sk.V[:,0].mean(),-(c[:,1]-sk.V[:,1].mean()))); zt=M['waist']-.045; w=np.where(c[:,2]<zt,3+17*np.clip((zt-c[:,2])/(zt-.17),0,1)**.8,-1); sk.V,sk.F,u=compact(sk.V,sk.F[np.minimum(np.abs(a-90),np.abs(a+90))>w]); sk.W=sk.W[u]; sk.pin=sk.pin[u]
    ja.pin=np.maximum(ja.pin,np.clip(bw(h,ja.W,'lowerarm','wrist')*1.6-.3,0,1)*.9)      # ghim ong tay de tay gio len khong tut
    out=simulate(h,P,[tr,sk,ja],wind=((-.4,1,.15),60)); X=h.pose(P); out[1]=push_out(out[1],out[0],.014); out[2]=push_out(out[2],out[1],.003); HL[0]=(h,1.)
    lo,hi=headbox(h); H=hi[2]-lo[2]; cy=(lo[1]+hi[1])/2; R={}
    R['da']=[part_body(h,X,lambda c,w:c[:,2]<.055)]; R['mat']=[part_eyes(h,X)]; R['giay']=[shoes(h)]; R['quan']=[finish_cloth(out[0])]; R['ao']=[finish_cloth(out[1]),finish_cloth(out[2])]
    # co dung cua ao dai
    n0=h.head[h.b('neck01')]; i=h.b('neck01'); nk=lambda p:h.G[i]@(np.asarray(p)-h.head[i])+h.P[i]; q=h.R[h.bodyv]
    ring=lambda z,k:[nk(A((a:=q[(np.abs(q[:,2]-z)<.012)&(np.abs(q[:,0])<.09)&(np.abs(q[:,1]-n0[1])<.09)])[:,0].max()*k*math.cos(t),(a[:,1].max()+a[:,1].min())/2+(a[:,1].max()-a[:,1].min())/2*k*math.sin(t),z)) for t in np.linspace(0,2*np.pi,33)[:-1]]
    z=M['neck']; V=np.array(ring(z-.004,1.10)+ring(z+.018,1.07)+ring(z+.040,1.05)); F=np.array([(j*32+k,j*32+(k+1)%32,(j+1)*32+(k+1)%32,(j+1)*32+k) for j in range(2) for k in range(32)]); R['ao'].append(shell(V,tri(F),.007))
    V,T=fuse(R['ao'],vox=.0042,close=.010); z0=M['waist']-.045; m=np.clip(1-np.abs(V[:,2]-z0)/.07,0,1)*(np.abs(V[:,0])<.21); V2=smoothv(V,T,40,.5); V=V*(1-m[:,None])+V2*m[:,None]; R['ao']=[(V,T)]
    R['toc']=[hair(h,X,th=.016,front=.70,side=.42,back=.05,part=0.)]
    b=lambda y,z_,x=0.:sk_pt(h,'head',A(x,cy+y,lo[2]+H*z_)); sp=lambda n,t,x,y:h.bone_pt(n,t)+A(x,y,0)
    R['toc'].append(tube([b(.075,.80),b(.098,.50),b(.095,.18),sp('spine02',.9,.0,.105),sp('spine03',.5,.010,.118),sp('spine04',.3,.022,.112),sp('spine05',.2,.030,.128)],[.060,.080,.074,.066,.060,.046,.006],26,flat=.36,up=A(0,1,0)))
    for s in(-1,1): R['toc'].append(tube([b(-.055,.86,s*.012),b(-.066,.72,s*.050),b(-.040,.52,s*.077),b(-.020,.22,s*.074),b(-.020,.02,s*.070)],[.012,.020,.020,.014,.003],12,flat=.45,up=A(s,-.4,0)))
    # non la: chop nhon, vanh rong, quai lua
    zr=lo[2]+H*.80; prof=[(.255,0),(.258,.006),(.200,.052),(.135,.106),(.066,.163),(.004,.212),(.001,.206),(.063,.155),(.132,.098),(.197,.045),(.250,.0)]; v,f=lathe(prof,n=56); a=np.arctan2(v[:,1],v[:,0]); v=v@rot([1,0,0],-9).T+A(0,cy+.012,zr); R['non']=[on_head(h,(v,f))]
    for k in(.30,.55,.80): r0=.258-.258*k; zz=.006+.206*k; vv,ff=lathe([(r0+.004,zz-.004),(r0+.007,zz),(r0+.004,zz+.004)],n=40); R.setdefault('nep',[]).append(on_head(h,(vv@rot([1,0,0],-9).T+A(0,cy+.012,zr),ff)))
    R['quai']=[on_head(h,tube([A(s*.098,cy-.01,zr+.012),A(s*.074,cy-.035,lo[2]+H*.42),A(s*.040,cy-.052,lo[2]+H*.12),A(0,cy-.056,lo[2]+H*.045)],[.006,.007,.007,.006],8,flat=.5)) for s in(-1,1)]
    # moi, long may
    # bo sen: ba bong, hai la
    p,fn,nn=grip_center(h,'.R'); d=nrm(A(-.10,-.18,1)); R['cuong']=[];R['sen']=[];R['nhuy']=[]
    for x,y,L,k in((-.085,-.02,.19,1.1),(-.005,-.045,.235,1.15),(-.03,.03,.14,.9)):
        e=p+d*L+A(x,y,0); R['cuong'].append(tube([p-d*.16+A(-x*.5,0,0),p,p+d*L*.6+A(x*.5,y*.5,0),e],[.006]*4,8))
        for rg,(m,r0,op,hh) in enumerate(((5,.016,.10,.075),(6,.022,.42,.070),(7,.026,.85,.058))):
            for j in range(m):
                t=2*np.pi*(j+rg*.5)/m; u=np.linspace(0,1,7); vv=np.linspace(-1,1,5); Q=[]
                for ui in u:
                    w=.030*k*math.sin(math.pi*min(1,ui*.88+.12))**.75; rr=(r0*math.sin(ui*2.0)+op*.055*ui**1.3)*k; z_=hh*k*(ui**.9)*(1-.18*op*ui); 
                    for vj in vv: Q.append(A((rr-.22*w*vj*vj)*math.cos(t)-w*vj*math.sin(t),(rr-.22*w*vj*vj)*math.sin(t)+w*vj*math.cos(t),z_))
                F=np.array([(a_*5+b_,a_*5+b_+1,(a_+1)*5+b_+1,(a_+1)*5+b_) for a_ in range(6) for b_ in range(4)]); q_=np.array(Q)@frame(d).T+e if 0 else np.array(Q)+e; R['sen'].append(shell(q_,tri(F),.004))
        R['nhuy'].append(ellipsoid(e+A(0,0,.018*k),A(.013,.013,.016)*k,None,12,8))
    for x,y,L,r,ti in((-.12,.0,.05,.080,.6),(.080,-.035,.07,.066,-.7)):
        e=p+d*L+A(x,y,0); R['cuong'].append(tube([p-d*.12,p,e],[.005]*3,8)); v,f=lathe([(0,0),(r*.4,.004),(r*.8,.018),(r,.034),(r*.985,.040),(r*.8,.024),(r*.4,.010),(0,.006)],n=28); a=np.arctan2(v[:,1],v[:,0]); v=v*A(1,1,1); v[:,2]+=.012*np.sin(a*3)*np.hypot(v[:,0],v[:,1])/r; R['cuong'].append((v@rot([0,1,0],ti*50).T@rot([1,0,0],28).T+e,f))
    return h,R
if __name__=='__main__':
    clear(); h,R=co_gai(); o={}
    for k,ps in R.items(): V,F=cat(*ps); o[k+'_V']=V.astype(np.float32); o[k+'_T']=np.asarray(F).astype(np.int32); print(k,len(V),len(F),V.min(0).round(2),V.max(0).round(2))
    lo,hi=headbox(h); o['head']=sk_pt(h,'head',(lo+hi)/2); o['neck']=h.bone_pt('neck01',.5); np.savez(sys.argv[1],**o)
