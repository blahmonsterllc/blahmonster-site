#pragma once
#include <Arduino.h>

// The phone controls. Everything is inline because the robot has no internet.
const char PAGE[] PROGMEM = R"HTML(<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Beetle</title>
<style>
*{box-sizing:border-box}
html,body{height:100%;margin:0;overflow:hidden;overscroll-behavior:none}
body{background:#16281f;color:#f3f0df;font:600 17px system-ui,sans-serif;
 display:flex;flex-direction:column;align-items:center;justify-content:space-between;gap:16px;
 padding:max(20px,env(safe-area-inset-top)) 20px max(24px,env(safe-area-inset-bottom));
 -webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
header{width:100%;max-width:420px;display:flex;justify-content:space-between;align-items:center}
h1{font-size:24px;margin:0}
#state{font-size:15px;color:#ffb39c}
#state.ok{color:#a9dfa0}
#pad{position:relative;width:min(78vw,52vh);aspect-ratio:1;border-radius:50%;
 background:#234334;border:3px solid #3f6b55;touch-action:none}
#stick{position:absolute;left:50%;top:50%;width:36%;height:36%;margin:-18%;border-radius:50%;
 background:#f2b632;pointer-events:none}
#pad span{position:absolute;color:#a8c4b5;font-size:14px;pointer-events:none}
.f{top:5%;left:0;right:0;text-align:center}.b{bottom:5%;left:0;right:0;text-align:center}
.l{left:6%;top:calc(50% - 9px)}.r{right:6%;top:calc(50% - 9px)}
button{width:100%;max-width:420px;min-height:60px;border:0;border-radius:16px;font:inherit;
 background:#3f6b55;color:#f3f0df;touch-action:manipulation}
button[aria-pressed=true]{background:#f3f0df;color:#16281f}
button:focus-visible{outline:3px solid #f2b632;outline-offset:3px}
@media (orientation:landscape) and (max-height:500px){#pad{width:58vh}button{min-height:44px}body{gap:8px;padding-top:10px;padding-bottom:10px}}
</style>
</head>
<body>
<header><h1>Beetle</h1><div id="state" role="status">Connecting</div></header>
<div id="pad" role="img" aria-label="Drive pad. Drag to walk, let go to stop. Arrow keys also work.">
<span class="f">Forward</span><span class="b">Back</span><span class="l">Left</span><span class="r">Right</span>
<div id="stick"></div></div>
<button id="eyes" aria-pressed="true">Eyes on</button>
<script>
const pad=document.getElementById('pad'),stick=document.getElementById('stick'),
 state=document.getElementById('state'),eyes=document.getElementById('eyes');
let x=0,y=0,finger=null,stops=0,eyesOn=true,wantEyes=null;
const keys=new Set();

function show(){stick.style.transform=`translate(${x*85}%,${-y*85}%)`}
function halt(){finger=null;keys.clear();x=y=0;stops=5;show()}
function aim(e){
  const b=pad.getBoundingClientRect(),reach=b.width*.31;
  let dx=(e.clientX-b.left-b.width/2)/reach,dy=(b.top+b.height/2-e.clientY)/reach;
  const far=Math.hypot(dx,dy);
  if(far>1){dx/=far;dy/=far}
  if(far<.15)dx=dy=0;
  if(!dx&&!dy&&(x||y))stops=5;
  x=dx;y=dy;show();
}
pad.addEventListener('pointerdown',e=>{if(finger!==null)return;finger=e.pointerId;pad.setPointerCapture(finger);aim(e)});
pad.addEventListener('pointermove',e=>{if(e.pointerId===finger)aim(e)});
for(const n of ['pointerup','pointercancel','lostpointercapture'])pad.addEventListener(n,e=>{if(e.pointerId===finger)halt()});
addEventListener('blur',halt);
document.addEventListener('visibilitychange',()=>{if(document.hidden)halt()});
document.addEventListener('contextmenu',e=>e.preventDefault());

const arrows={ArrowUp:[0,1],ArrowDown:[0,-1],ArrowLeft:[-1,0],ArrowRight:[1,0]};
function key(e,down){
  if(!arrows[e.key])return;
  e.preventDefault();
  down?keys.add(e.key):keys.delete(e.key);
  if(!keys.size)return halt();
  x=y=0;for(const k of keys){x+=arrows[k][0];y+=arrows[k][1]}
  const far=Math.hypot(x,y);if(far>1){x/=far;y/=far}
  if(!far)stops=5;
  show();
}
addEventListener('keydown',e=>key(e,true));addEventListener('keyup',e=>key(e,false));

eyes.addEventListener('click',()=>{wantEyes=!eyesOn;showEyes(wantEyes)});
function showEyes(on){eyesOn=on;eyes.textContent=on?'Eyes on':'Eyes off';eyes.setAttribute('aria-pressed',on)}

async function ask(path){
  const c=new AbortController(),t=setTimeout(()=>c.abort(),800);
  try{const r=await fetch(path,{signal:c.signal,cache:'no-store'});if(!r.ok)throw 0;return await r.json()}
  finally{clearTimeout(t)}
}
const wait=ms=>new Promise(r=>setTimeout(r,ms));
// One request at a time, so an old command can't overtake a newer one.
(async()=>{let idle=0;for(;;){
  try{
    const moving=x||y;
    if(moving||stops>0){
      if(!moving)stops--;
      const cap=v=>Math.round(Math.max(-1,Math.min(1,v))*100);
      await ask(`/drive?l=${cap(y+x)}&r=${cap(y-x)}`);
    }else if(wantEyes!==null){
      const on=wantEyes;await ask('/eyes?on='+(on?1:0));if(wantEyes===on)wantEyes=null;
    }else if(++idle>=10){
      idle=0;const s=await ask('/status');if(wantEyes===null)showEyes(s.eyes);
    }else{await wait(100);continue}
    state.textContent='Connected';state.className='ok';
  }catch{state.textContent='Not connected';state.className='';await wait(300)}
  await wait(80);
}})();
</script>
</body>
</html>)HTML";
