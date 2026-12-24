// Chế độ Học mà chơi: chọn sao, đọc câu hỏi, trả lời, xem kết quả
const {URL,REPO}=require('./chung.js');
const B=JSON.parse(require('fs').readFileSync(REPO+'/data/quiz_bank.json'));const Q=B.questions;
module.exports=async(p,out)=>{let n=0;const chup=async t=>{const r=await (await p.$('#quiz-shell')).boundingBox();await p.screenshot({path:`${out}/h_${n++}_${t}.png`,clip:r});console.log(t)};
 await p.goto(URL+'/',{waitUntil:'domcontentloaded'});
 await p.waitForFunction(()=>window.__monopolyScene?.stage?.environment&&document.querySelector('#btn-quick-play'),null,{timeout:120000,polling:300});await p.waitForTimeout(2000);
 await p.evaluate(()=>{document.querySelector('[data-play-mode=quiz]').click()});await p.waitForTimeout(400);
 await p.evaluate(()=>document.querySelector('#btn-quick-play').click());
 const T=Date.now();let st=0;
 while(Date.now()-T<90000){await p.waitForTimeout(500);
  const s=await p.evaluate(()=>{const o=window.__monopolyScene.opening;if(o?.active)o.finish?.();const v=id=>{const e=document.getElementById(id);return e&&!e.classList.contains('hidden')};
   const m=document.getElementById('turn-order-modal');if(v('turn-order-modal'))m.querySelector('button')?.click();
   if(v('quiz-modal')){const h=document.getElementById('quiz-shell');return {quiz:true,star:h.querySelectorAll('.quiz-star-btn').length,txt:h.innerText.slice(0,400)}}
   const b=[...document.querySelectorAll('#action-bar button')].filter(x=>!x.disabled).map(x=>x.id);const r=document.querySelector('#act-roll');if(r&&!r.disabled)r.click();return {b}});
  if(s.quiz){console.log(JSON.stringify(s));if(s.star&&st===0){st=1;await p.waitForTimeout(500);await chup('sao');await p.evaluate(()=>document.querySelectorAll('.quiz-star-btn')[2].click());}
   else if(st===1&&!s.star){st=2;await p.waitForTimeout(700);await chup('cau');const cau=await p.evaluate(()=>({q:document.querySelector('.quiz-question').innerText.trim(),o:[...document.querySelectorAll('.quiz-option span:last-child')].map(x=>x.innerText.trim())}));const all=[...Object.values(B.tiles).flatMap(x=>x.questions),...(Array.isArray(B.lessons)?B.lessons:Object.values(B.lessons).flatMap(x=>x.questions||x))];const qq=all.find(x=>x.question===cau.q);const ix=qq?.type==='choice'?Math.max(0,cau.o.indexOf(qq.options[qq.answerIndex])):-1;console.log('DUNG',ix,cau.q,cau.o.join('|'));if(ix<0)return;await p.evaluate(i=>document.querySelectorAll('.quiz-option')[i].click(),ix);await p.waitForTimeout(300);await chup('chon');await p.evaluate(()=>document.querySelector('#quiz-submit').click());await p.waitForTimeout(2500);await chup('kq');console.log(await p.evaluate(()=>document.getElementById('quiz-shell').innerText));break}}
  else if(Math.random()<.2)console.log(JSON.stringify(s));}
 await p.waitForTimeout(300);
};
