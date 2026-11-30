try{Object.defineProperty(HTMLCanvasElement.prototype,'requestPointerLock',{value:undefined,configurable:true});}catch(e){}
window.__bot={frames:0,start(){
  const g=window.__grp; const K=(c,v)=>document.dispatchEvent(new KeyboardEvent(v?'keydown':'keyup',{code:c}));
  let f=0, lastHook=-99, att=-1, tries=0;
  const alive=()=>g.enemies.filter(e=>!(e.dead||e.hp<=0));
  const look=(x,y,z,k)=>{const P=g.P,c=g.camera.position;const ty=Math.atan2(-(x-c.x),-(z-c.z));let dy=ty-P.yaw;dy=Math.atan2(Math.sin(dy),Math.cos(dy));P.yaw+=dy*k;const tp=Math.atan2(y-c.y,Math.hypot(x-c.x,z-c.z));P.pitch+=(tp-P.pitch)*k;return Math.abs(dy);};
  window.__bot.tick=()=>{window.__bot.frames++; if(g.state==='cards'){try{g.pickCard(0);}catch(e){}return;} if(g.state!=='play')return;
    f++; g.P.hp=100; K('KeyW',true);
    const HK=g.HK;
    if(HK.state===0){ att=-1;
      if(f-lastHook>14){ if(tries>0) g.P.yaw+=0.9; g.P.pitch=0.5; g.fireHook(); lastHook=f; tries++; } }
    else if(HK.state===1){ }
    else if(HK.state===2){ tries=0; if(att<0) att=f;
      // look a bit ahead of anchor so rope + city visible
      look(HK.x,HK.y-6,HK.z,0.08);
      const a=alive(); if(a.length && (f%3==0)){ const e=a[0]; if(Math.hypot(e.x-g.P.x,e.z-g.P.z)<30){ look(e.x,e.y+1,e.z,0.25); g.tryFire(); } }
      if(f-att>32){ K('Space',true); setTimeout(()=>K('Space',false),40); att=-1; lastHook=f-8; } }
    if(f%240==60 && alive().length<3){ const P=g.P; for(let i=0;i<4;i++){ try{g.spawnEnemyAt(i%2?'runner':'grunt',P.x-Math.sin(P.yaw)*18+(i-1.5)*3,0,P.z-Math.cos(P.yaw)*18);}catch(e){} } }
  };
}};
