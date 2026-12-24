// Xoay khối 3D trên thẻ Hà Nội, mỗi khung một ảnh
const {URL}=require('./chung.js');
module.exports=async(p,out,W,H)=>{
 await p.goto(URL+'/',{waitUntil:'domcontentloaded'});
 await p.waitForFunction(()=>window.__monopolyScene?.stage?.environment&&document.querySelector('#btn-quick-play'),null,{timeout:120000,polling:300});await p.waitForTimeout(2500);
 await p.evaluate(()=>document.querySelector('#btn-quick-play').click());
 for(let i=0;i<30;i++){await p.waitForTimeout(700);const s=await p.evaluate(()=>{const o=window.__monopolyScene.opening;if(o?.active)o.finish?.();const m=document.getElementById('turn-order-modal');if(!m.classList.contains('hidden')){(m.querySelector('button')||{click(){}}).click()}return !!document.querySelector('#action-bar button')&&m.classList.contains('hidden')&&document.getElementById('lobby-modal').classList.contains('hidden')});if(s)break}
 await p.waitForTimeout(1500);await p.evaluate(()=>window.__monopolyScene.callbacks.onNodeInspect('ha_noi'));await p.waitForTimeout(5000);
 const e=await p.$('#landing-deed-shell');const r=await e.boundingBox();const c=await p.evaluate(()=>{const c=document.querySelector('#landing-deed-shell canvas').getBoundingClientRect();return [c.x+c.width/2,c.y+c.height*.55]});
 await p.mouse.move(c[0]+90,c[1]);await p.mouse.down();
 const clip={x:Math.round(r.x),y:Math.round(r.y),width:Math.round(r.width),height:Math.round(r.height)};
 for(let i=0;i<95;i++){const u=i/94,q=u*u*(3-2*u);await p.mouse.move(c[0]+90-250*q,c[1]-8*Math.sin(q*3.14));await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));await p.screenshot({path:`${out}/x${String(i).padStart(3,'0')}.png`,clip});}
 await p.mouse.up();console.log('OK',JSON.stringify(clip));
};
