// canh.js: các cảnh của phim giới thiệu. Mỗi cảnh có số giây (sec), bước chuẩn bị (prepare) và đường máy quay (setup).
const chung0=require('./chung.js');
const css='#lobby-modal,.modal-backdrop,.hud-top,.left-column,.left-asset-drawer,.ticker-dock,.hud-bottom,#sovereignty-inset,.lobby-modal,#qa-camera-bar,.modal,.modal-overlay,.mo-man,.toast,.money-float,.float-text,.floating-text,.floating-text-3d,.float-money{display:none!important}';
exports.fontCss=chung0.fontCss();
exports.url=chung0.URL+'/?qa=pilot1&s=3';exports.css=css;
// Chạy một lần trước mỗi cảnh: máy quay đi theo khoá, người chơi, tiện ích
const chung=()=>{
 const s=window.__monopolyScene;const P=['p1','p2','p3','p4'].map((id,i)=>({id,name:['An','Bình','Chi','Dũng'][i],colorIdx:i,nodeId:'go_khoi_hanh'}));window.__P=P;
 const V=s.camera.position.constructor;window.__V3=V;const E=x=>x*x*(3-2*x);
 const cr=(A,u)=>{const n=A.length-1,f=Math.min(n-1e-6,Math.max(0,u*n)),i=Math.floor(f),t=f-i,g=k=>A[Math.max(0,Math.min(n,k))];const [a,b,c,d]=[g(i-1),g(i),g(i+1),g(i+2)];return a.map((_,k)=>.5*((2*b[k])+(-a[k]+c[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(-a[k]+3*b[k]-3*c[k]+d[k])*t*t*t))};
 window.__cam=(pos,tgt)=>{s.camera.position.set(...pos);s.camera.up.set(0,1,0);s.camera.lookAt(new V(...tgt));s.controls.target.set(...tgt)};
 window.__path=(P,L,sec,ease=E)=>()=>{const u=ease(Math.min(1,window.__t/sec));window.__cam(cr(P,u),cr(L,u))};
 window.__view=()=>{};
 s.opening={active:true,update(){window.__view()},finish(){}};
 s._hasInitialSynced=true;s.autoZoomDrum=false;s.cameraMode='overview';s._userCameraMode='overview';s._userCameraHoldUntil=1e15;
 window.__plan=[];window.__shot=t=>{window.__t=t;while(window.__plan.length&&window.__plan[0][0]<=t)window.__plan.shift()[1]()};
 window.__own=(o,anim=false)=>s.syncOwnership(o,P,{animateNew:anim,skipCoinArc:true});
 window.__settle=()=>{for(const d of s.provinceDiorama.values()){d.liftT=d.owned?1:0;d.currentY=d.owned?d.targetY:d.restY;d.vY=0;}};
 s.setInspectedNode?.(null);s._hoveredNodeId=null;for(const v of s.nodeVisuals.values())if(v.labelDiv)v.labelDiv.style.display='none';
};
const O={cuc_bac:['p1',1],ha_noi:['p2',3],quang_ninh:['p1',2],lao_cai:['p3',2],nghe_an:['p4',1],hue:['p1',3],da_nang:['p3',3],khanh_hoa:['p2',2],lam_dong:['p4',2],gia_lai:['p1',1],tp_hcm:['p4',3],can_tho:['p2',2],ca_mau:['p3',1],an_giang:['p1',2],son_la:['p2',1],sb_noi_bai:['p4',1],sb_tan_son_nhat:['p3',1],sb_da_nang:['p2',1],cuc_nam:['p4',1]};
const own=Object.fromEntries(Object.entries(O).map(([k,[o,s]])=>[k,{o,s,m:false}]));
const prep=(ow,chars=['co_gai','trung_trac','tran_hung_dao','em_be'],extra='')=>new Function(`return (async()=>{(${chung})();const s=window.__monopolyScene;s._ensurePlayerTokens(window.__P);window.__own(${JSON.stringify(ow)});window.__settle();for(const [i,c] of ${JSON.stringify(chars)}.entries())await s.setPlayerCharacter('p'+(i+1),c);s.setWeatherAndRound('sunny',1,4);${extra}})()`);
const F=f=>new Function(`return (${f})()`);
const NL='.sovereignty-label{display:none!important}';
exports.scenes={
 mo:{sec:6,prepare:prep({}),setup:()=>{const s=window.__monopolyScene;const m=[...s.nodeVisuals.values()];
   const P=[[-2,31,62],[4,29.5,63],[25,21,60],[39,13,38],[36,27,40]],L=[[-112,32,16],[-98,30,8],[-24,12,-6],[1,2,-1],[0,.5,-1]];window.__view=window.__path(P,L,6);
   const list=[...s.provinceDiorama.values()].map(d=>({d,z:d.baseZ+(d.localCenterZ||0)})).sort((a,b)=>a.z-b.z);list.forEach((o,i)=>window.__plan.push([3.3+i/33*1.7,()=>{o.d.vY=(o.d.vY||0)+6.2}]));m.forEach((v,i)=>window.__plan.push([3.4+i/56*1.9,()=>{v.bounceTimer=.22}]));window.__plan.sort((a,b)=>a[0]-b[0])}},
 ban:{sec:6,prepare:prep(own),setup:()=>{window.__view=window.__path([[37,8.5,33],[38,9.5,15],[32,15,9],[20,25,27]],[[14,1.5,8],[11,1.5,-5],[7,1.5,-3],[3.5,0,-.5]],6,x=>x)}},
 nguoi:{css:NL,sec:3,prepare:prep(own),setup:()=>{const s=window.__monopolyScene;const put=(p,n)=>{const tv=s.tokenVisuals.get(p);tv.nodeId=n;const q=s._getTokenWorldPos(n,tv.idx);tv.mesh.position.copy(q);tv.shadow.position.set(q.x,q.y+.025,q.z)};
   put('p1','can_tho');put('p2','cuc_nam');put('p3','sb_tan_son_nhat');put('p4','vinh_long');s.playTokenWalk('p1',['cuc_nam','vinh_long','co_hoi_nam']);s.playTokenWalk('p2',['vinh_long','co_hoi_nam','dong_thap']);s.playTokenWalk('p3',['can_tho','cuc_nam','vinh_long']);
   window.__view=()=>{const a=s.tokenVisuals.get('p1').mesh.position,t=window.__t;window.__f=window.__f||a.clone();window.__f.lerp(a,.12);const f=window.__f;window.__cam([f.x-3.6+t*.5,3.7,f.z+5.6-t*.25],[f.x-.6,2.55,f.z-.4])}}},
 bo12:{css:NL,sec:6,settle:1500,prepare:prep(own,undefined,`
   const D=s.characters.characters,n=D.length;window.__bo=[];for(let i=0;i<n;i++){const e=await s._loadCharacter(D[i].id);const c=s._buildCharacter(e,i%4);const a=(i-(n-1)/2)*.123;c.grp.scale.setScalar(4.1);c.grp.position.set(Math.sin(a)*46,0.08,-2+Math.cos(a)*46+8);c.grp.rotation.y=a*.75;s.scene.add(c.grp);c.rig.update?.(0.016,'idle',{});window.__bo.push(c)}`),
   setup:()=>{const s=window.__monopolyScene;window.__view=()=>{const u=window.__t/6,a=-.56+u*1.12;window.__cam([Math.sin(a)*63.5,5.6,6+Math.cos(a)*63.5],[Math.sin(a)*52,3.6,6+Math.cos(a)*50]);for(const c of window.__bo)c.rig.update(1/30,'idle',{})}}},
 tau:{css:NL,sec:3,prepare:prep(own),setup:()=>{const s=window.__monopolyScene;const tv=s.tokenVisuals.get('p2');tv.nodeId='nghe_an';const q=s._lanePos('nghe_an');tv.mesh.position.copy(q);s.playTokenWalk('p2',['khi_van_dong','ha_tinh','quang_tri','sb_da_nang','cuc_dong','hue','co_hoi_dong','da_nang','thue_di_san','quang_ngai']);
   window.__view=()=>{const a=tv.mesh.position,t=window.__t;window.__f=window.__f||a.clone();window.__f.lerp(a,.16);const f=window.__f;window.__cam([f.x+7.6,4.9-.2*t,f.z+7.6-t*1.2],[f.x-.6,2.2,f.z+1.1])}}},
 thuyen:{css:NL,sec:3,prepare:prep(own,['lai_do','trung_trac','tran_hung_dao','em_be']),setup:()=>{const s=window.__monopolyScene;const tv=s.tokenVisuals.get('p1');tv.nodeId='ca_mau';tv.mesh.position.copy(s._lanePos('ca_mau'));s.playTokenWalk('p1',['khi_van_nam','an_giang','thue_thu_nhap','sb_tan_son_nhat','can_tho','cuc_nam','vinh_long','co_hoi_nam','dong_thap']);
   window.__view=()=>{const a=tv.mesh.position,t=window.__t;window.__f=window.__f||a.clone();window.__f.lerp(a,.16);const f=window.__f;window.__cam([f.x-6.2+t*1.2,4.2,f.z+6.4],[f.x-.6,2.2,f.z-.6])}}},
 quay:{sec:6,prepare:prep(own),setup:()=>{const s=window.__monopolyScene;const c=s.getDrumWorldPos();window.__plan=[[.35,()=>s.playDiceRoll({mode:'bronze_drum_14',slotIndex:8,numberSlotIndex:8,bonusTriggered:false},'p1')]];
   window.__view=()=>{const u=window.__t/6,a=.5+u*1.15,r=11.2-u*3.4,h=8.6-u*1.2;window.__cam([c.x+Math.sin(a)*r,c.y+h,c.z+Math.cos(a)*r],[c.x,c.y+.1,c.z])}}},
 mua:{css:'.an-nhan '+NL,sec:9,prepare:prep(Object.fromEntries(Object.entries(own).filter(([k])=>k!=='hue'&&k!=='da_nang'))),setup:()=>{const s=window.__monopolyScene;s.setPlayerCash('p1',1500);const o0=Object.fromEntries(Object.entries(window.__O).filter(([k])=>k!=='hue'&&k!=='da_nang'));
   const tv=s.tokenVisuals.get('p1');tv.nodeId='hue';const q=s._getTokenWorldPos('hue',0);tv.mesh.position.copy(q);tv.shadow.position.set(q.x,q.y+.025,q.z);
   window.__plan=[[.15,()=>s.playPurchasePaymentFx('p1','hue',220)],[3.0,()=>window.__own({...o0,hue:{o:'p1',s:1,m:false}},true)],[6.0,()=>window.__own({...o0,hue:{o:'p1',s:3,m:false}},true)]];
   const d=s.provinceDiorama.get('hue');const pv={x:(d.liftX??d.baseX)+(d.localCenterX||0)*1.14,z:(d.liftZ??d.baseZ)+(d.localCenterZ||0)*1.14};
   const A=window.__path([[30.5,7.4,11.5],[27.5,6.8,8.6],[25,6.9,6.6]],[[21.5,2.6,3.2],[19.5,3.0,2.4],[13,3.4,-.6]],3),B=window.__path([[pv.x+7.2,8.6,pv.z+8.2],[pv.x+4.4,8.4,pv.z+5.6]],[[pv.x,2.6,pv.z],[pv.x,5.2,pv.z]],3),C=window.__path([[25.6,5.9,9.2],[23.4,4.7,7.0]],[[20.3,3.5,2.9],[20.0,2.9,2.9]],3);
   window.__view=()=>{const t=window.__t;document.body.classList.toggle('an-nhan',t>=6);if(t<3)return A();if(t<6){window.__t=t-3;B();window.__t=t;return}window.__t=t-6;C();window.__t=t}}},
 bao:{sec:3,settle:7000,prepare:prep(own,undefined,`s.setWeatherAndRound('storm',2,10);`),setup:()=>{window.__view=window.__path([[33,13,22],[29,10,14]],[[8,1.5,0],[8,1.5,-2]],3,x=>x)}},
 dem:{sec:3,settle:7000,prepare:prep(own,undefined,`s.setTimeOverride('night');s.setWeatherAndRound('sunny',8,1);for(let i=0;i<60&&s.stage.mix<.985;i++)await new Promise(r=>setTimeout(r,500));`),setup:()=>{window.__view=window.__path([[35,9,26],[33,11,12]],[[7,1.5,4],[8,1.5,-3]],3,x=>x)}},
 ket:{sec:6,prepare:prep(own),setup:()=>{window.__view=window.__path([[26,15,30],[44,24,50],[66,34,72]],[[0,1,0],[-4,4,-6],[-14,14,-18]],6)}},
};
for(const k of ['mua'])exports.scenes[k].setup=new Function(`window.__O=${JSON.stringify(own)};return (${exports.scenes[k].setup})()`);
// Danh thắng: mỗi khối 1,5 giây, đặt trên bàn gỗ, mỗi khối một phông nền khác
const DANH=['ha_noi_l3','cao_bang_l2','quang_ninh_l3','hue_l3','da_nang_l3','khanh_hoa_l3','tp_hcm_l1','can_tho_l2'];exports.DANH=DANH;
DANH.forEach((k,i)=>{exports.scenes['d'+i]={css:NL,sec:1.6,settle:1200,prepare:new Function(`return (async()=>{await (${prep({}).toString()})();const s=window.__monopolyScene;const g=await s.loadModelForViewer(s.modelUrlFor('${k}'));const o=(g.scene||g).clone(true);
   o.traverse(m=>{if(m.isMesh){m.castShadow=true;m.receiveShadow=true}});const K=9;o.scale.multiplyScalar(K);const at=window.__at=[[-10,42],[12,44],[-6,43],[8,42],[-10,42],[10,44],[-4,43],[6,42]][${i}];o.position.set(at[0],TABLE,at[1]);s.scene.add(o);window.__o=o;s.dirLight.target.position.set(at[0],0,at[1]);s.dirLight.target.updateMatrixWorld();s.dirLight.position.x+=at[0];s.dirLight.position.z+=at[1];
   for(const q of s.scene.children){}})()`.replace('TABLE','(0.08)')),setup:new Function(`const A=${[ -0.95,0.55,-0.6,0.35,-1.05,0.75,-0.35,0.2][i]};window.__view=()=>{const u=window.__t/1.6,a=A+u*.34,r=25-u*2.6,[x,z]=window.__at;window.__cam([x+Math.sin(a)*r,(0.08)+9.4-u*1.6,z+Math.cos(a)*r],[x,(0.08)+3.6,z])}`)}});
