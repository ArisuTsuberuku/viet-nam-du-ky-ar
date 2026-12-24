// khung.js: quay phim trong trò chơi với đồng hồ ảo. node khung.js <canh.js> <tên cảnh> <thư mục ra> [fps]
const {chromium}=require('playwright');const {ARGS}=require('./chung.js');const fs=require('fs');const path=require('path');
const init=()=>{
  const R={now:performance.now.bind(performance),raf:window.requestAnimationFrame.bind(window),st:window.setTimeout.bind(window),ct:window.clearTimeout.bind(window),dn:Date.now.bind(Date)};
  window.__R=R;let on=false,vt=0,db=0,q=[],T=new Map(),id=1e6;
  performance.now=()=>on?vt:R.now();Date.now=()=>on?db+vt:R.dn();
  window.requestAnimationFrame=f=>{if(on){q.push(f);return ++id}return R.raf(t=>{if(on)q.push(f);else f(t)})};
  window.setTimeout=(f,ms=0,...a)=>{if(!on||window.__realTimer)return R.st(f,ms,...a);T.set(++id,{at:vt+(+ms||0),f:()=>typeof f==='function'&&f(...a)});return id};
  window.clearTimeout=i=>{T.delete(i);R.ct(i)};
  const flush=async()=>{for(let i=0;i<6;i++)await Promise.resolve()};
  window.__vt={start(){vt=R.now();db=R.dn()-vt;on=true},get now(){return vt},
    async step(ms,cb){vt+=ms;for(let g=0;g<20;g++){const due=[...T].filter(([,t])=>t.at<=vt).sort((a,b)=>a[1].at-b[1].at);if(!due.length)break;for(const [k,t] of due){T.delete(k);t.f();await flush()}}
      await flush();cb&&cb(vt);const c=q;q=[];for(const f of c)f(vt);await flush()}};
};
(async()=>{
 const [sf,name,out,fps='30']=process.argv.slice(2);const S=require(path.resolve(sf));const sc=S.scenes[name];if(!sc)throw Error('không có cảnh '+name);
 const W=+(process.env.W||1920),H=+(process.env.HH||1080),F=+fps,only=process.env.ONLY?process.env.ONLY.split(',').map(Number):null;
 fs.mkdirSync(out,{recursive:true});
 const b=await chromium.launch({args:ARGS});
 const p=await b.newPage({viewport:{width:W,height:H},deviceScaleFactor:1});
 p.on('pageerror',e=>console.log('PAGEERR',e.message,(e.stack||'').split('\n')[1]));p.on('console',m=>{if(m.type()==='error'&&!/ERR_/.test(m.text()))console.log('CON',m.text().slice(0,300))});
 await p.route(/fonts\.googleapis/,r=>r.fulfill({contentType:'text/css',body:S.fontCss||''}));await p.route(/fonts\.gstatic/,r=>r.abort());
 await p.addInitScript(init);
 await p.goto(sc.url||S.url,{waitUntil:'domcontentloaded'});
 await p.waitForFunction(()=>window.__monopolyScene?.stage?.environment&&window.__monopolyScene.tableProps?.ready&&window.__monopolyScene.faces&&window.__monopolyScene.nodeVisuals.size>50&&window.__monopolyScene.provinceDiorama.size>30,null,{timeout:120000,polling:300});await p.waitForTimeout(1500);
 if(S.css)await p.addStyleTag({content:S.css+(sc.css||'')});
 await p.evaluate(()=>{const s=window.__monopolyScene;s._adaptResolution=()=>{};s._screenWatch={step:()=>false};s.renderer.setPixelRatio(1);s.composer?.setPixelRatio?.(1);s.onResize()});
 if(sc.prepare)await p.evaluate(sc.prepare);await p.waitForTimeout(sc.settle??4000);
 await p.evaluate(()=>window.__vt.start());await p.evaluate(sc.setup||(()=>{}));
 if(process.env.SND){const ev=await p.evaluate(async([N,F])=>{const {SAMPLE_MAP}=await import('/app/audioBank.js');const s=window.__monopolyScene,fx=s.soundFx,ev=[];let T=0;
   for(const k in SAMPLE_MAP)fx[k]=(...a)=>{const r=SAMPLE_MAP[k](...a);if(r)ev.push([+T.toFixed(4),r[0],r[1]||{},k])};
   if(s.composer)s.composer.render=()=>{};s.renderer.render=()=>{};
   for(let i=0;i<N;i++)await window.__vt.step(1000/F,()=>{T=i/F;window.__shot?.(i/F)});return ev},[Math.round(sc.sec*F),F]);fs.writeFileSync(out+'.json',JSON.stringify(ev));console.log('TIENG',name,ev.length);await b.close();return}
 const N=Math.round(sc.sec*F);const t0=Date.now();
 for(let i=0;i<N;i++){
  if(only&&!only.includes(i)){await p.evaluate(async([ms,t])=>{const s=window.__monopolyScene;const c=s.composer||{},k=c.render;c.render=()=>{};await window.__vt.step(ms,()=>window.__shot?.(t));c.render=k},[1000/F,i/F]);continue}
  await p.evaluate(async([ms,t])=>{await window.__vt.step(ms,()=>window.__shot?.(t))},[1000/F,i/F]);
  await p.screenshot({path:`${out}/${String(i).padStart(5,'0')}.jpg`,type:'jpeg',quality:93,timeout:60000,animations:'allow'});
  if(i%30===0)console.log(name,i,'/',N,((Date.now()-t0)/(i+1)|0)+'ms/khung');
 }
 console.log('XONG',name,N,((Date.now()-t0)/1000|0)+'s');await b.close();
})().catch(e=>{console.error('LOI',e.stack);process.exit(1)});
