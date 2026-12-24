// giao_dien.js <thư mục ra> <rộng> <cao> <DPR> <ui|xoay|hoi>: chụp giao diện thật
const {chromium}=require('playwright');const fs=require('fs');
const {ARGS,fontCss}=require('./chung.js');const css=fontCss();
(async()=>{const [out,W,H,D,kb]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});const mob=+W<900;
const b=await chromium.launch({args:ARGS});
const p=await b.newPage({viewport:{width:+W,height:+H},deviceScaleFactor:+D,hasTouch:mob,isMobile:mob});p.on('pageerror',e=>console.log('PAGEERR',e.message));
await p.route(/fonts\.googleapis/,r=>r.fulfill({contentType:'text/css',body:css}));
await p.addInitScript(()=>{window.__fast=true;const iv=setInterval(()=>{const s=window.__monopolyScene;if(!s||!s.composer)return;clearInterval(iv);s._adaptResolution=()=>{};s._screenWatch={step:()=>false};const f=s.composer.render.bind(s.composer);s.composer.render=(...a)=>{if(!window.__fast)f(...a)};const rr=s.renderer.render.bind(s.renderer);s.renderer.render=(sc,c)=>{if(window.__fast&&sc===s.scene)return;rr(sc,c)};},5);});
await require('./giao_dien_'+kb+'.js')(p,out,+W,+H);await b.close();})().catch(e=>{console.error('LOI',e.stack);process.exit(1)});
