const {URL}=require('./chung.js');
// chụp màn hình trò chơi thật ở một cỡ máy: sảnh, bàn chơi khi tới lượt, thẻ tỉnh, phần Học
module.exports=async(p,out,W,H)=>{const ten=`${W}x${H}`;const ve=async()=>{await p.evaluate(()=>{window.__fast=false});await p.waitForTimeout(5000);await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>{window.__fast=true;r()}))))};
 await p.goto(URL+'/',{waitUntil:'domcontentloaded'});
 await p.waitForFunction(()=>window.__monopolyScene?.stage?.environment&&document.querySelector('#btn-quick-play')&&window.__monopolyScene.tableProps?.ready,null,{timeout:120000,polling:300});await p.waitForTimeout(3000);await ve();
 await p.screenshot({path:`${out}/${ten}_1_sanh.png`,timeout:60000});
 await p.evaluate(()=>document.querySelector('#btn-quick-play').click());
 for(let i=0;i<60;i++){await p.waitForTimeout(700);const s=await p.evaluate(()=>{const o=window.__monopolyScene.opening;if(o?.active)o.finish?.();const m=document.getElementById('turn-order-modal');if(!m.classList.contains('hidden'))m.querySelector('button')?.click();return !!document.querySelector('#act-roll')&&m.classList.contains('hidden')});if(s)break}
 await p.waitForTimeout(2500);await ve();await p.screenshot({path:`${out}/${ten}_2_ban.png`,timeout:60000});
 await p.evaluate(()=>window.__monopolyScene.callbacks.onNodeInspect('hue'));await p.waitForTimeout(6000);await p.screenshot({path:`${out}/${ten}_3_the.png`,timeout:60000});
 await p.evaluate(()=>document.querySelector('#deed-tab-learn')?.click());await p.waitForTimeout(1500);await p.screenshot({path:`${out}/${ten}_4_hoc.png`,timeout:60000});console.log('XONG',ten);
};
