"""Gói dữ liệu cơ thể người MakeHuman (CC0) thành 1 tệp .npz nhỏ để dựng tượng."""
import json, sys, numpy as np
from pathlib import Path
D=Path(sys.argv[1]); out=sys.argv[2]
V=[];F=[];G=[];g='';UV=[];FU=[]
for l in open(D/'3dobjs/base.obj'):
    p=l.split()
    if not p: continue
    if p[0]=='v': V.append([float(x) for x in p[1:4]])
    elif p[0]=='g': g=p[1]
    elif p[0]=='f':
        F.append([int(x.split('/')[0])-1 for x in p[1:5]]+([-1] if len(p)<5 else [])); G.append(g)
V=np.array(V,np.float32);F=np.array(F,np.int32)
names=sorted(set(G)); gi=np.array([names.index(x) for x in G],np.int16)
sk=json.load(open(D/'rigs/default.mhskel')); w=json.load(open(D/'rigs/default_weights.mhw'))['weights']
bones=list(sk['bones']); 
order=[];
def add(b):
    if b in order: return
    p=sk['bones'][b]['parent']
    if p: add(p)
    order.append(b)
for b in bones:add(b)
par=np.array([order.index(sk['bones'][b]['parent']) if sk['bones'][b]['parent'] else -1 for b in order])
J=sk['joints']; js=[];
for b in order:
    for e in('head','tail'): js.append(J[sk['bones'][b][e]])
jl=np.array([len(j) for j in js]); jf=np.concatenate(js)
wb=[];wv=[];ww=[]
for i,b in enumerate(order):
    for v,x in w.get(b,[]): wb.append(i);wv.append(v);ww.append(x)
T={}
def tgt(rel):
    a=[l.split() for l in open(D/'targets'/rel) if l.strip() and l[0]!='#']
    if not a: return np.zeros(0,np.int32),np.zeros((0,3),np.float32)
    a=np.array(a,float); return a[:,0].astype(np.int32),a[:,1:].astype(np.float32)
sel=[]
for gd in('male','female'):
    for ag in('young','old','child'):
        sel.append(f'macrodetails/asian-{gd}-{ag}.target')
        for m in('averagemuscle','maxmuscle','minmuscle'):
            for we in('averageweight','minweight','maxweight'):
                sel.append(f'macrodetails/universal-{gd}-{ag}-{m}-{we}.target')
        sel.append(f'macrodetails/proportions/{gd}-{ag}-averagemuscle-averageweight-idealproportions.target')
save={}
for s in sel:
    if (D/'targets'/s).exists():
        i,d=tgt(s); k=Path(s).stem; save['ti_'+k]=i; save['td_'+k]=d.astype(np.float16)
    else: print('missing',s)
np.savez_compressed(out,V=V,F=F,gi=gi,gnames=np.array(names),bones=np.array(order),par=par,jl=jl,jf=jf,wb=np.array(wb,np.int16),wv=np.array(wv,np.int32),ww=np.array(ww,np.float32),**save)
print(V.shape,F.shape,len(order),[n for n in names if not n.startswith('joint')])
