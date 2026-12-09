try{Object.defineProperty(HTMLCanvasElement.prototype,'requestPointerLock',{value:undefined,configurable:true});}catch(e){}
window.__ev=[];window.__bot={frames:0,start(){
  const g=window.__grp, S=window.__SCN||{}; const K=(c,v)=>document.dispatchEvent(new KeyboardEvent(v?'keydown':'keyup',{code:c}));
  const plan=S.plan||['swing','mg','swing','rocket','swing','sniper','swing','blade'];
  const SEG=S.seg||150; let f=0,lastHook=-99,att=-1,tries=0,spawned=-1,focusUsed=false;
  let lastAlive=0,lastSc=0; const E=t=>window.__ev.push([window.__vt_f||0,t]);
  const alive=()=>g.enemies.filter(e=>!(e.dead||e.hp<=0));
  const look=(x,y,z,k)=>{const P=g.P,c=g.camera.position;const ty=Math.atan2(-(x-c.x),-(z-c.z));let dy=ty-P.yaw;dy=Math.atan2(Math.sin(dy),Math.cos(dy));P.yaw+=dy*k;const tp=Math.atan2(y-c.y,Math.hypot(x-c.x,z-c.z));P.pitch+=(tp-P.pitch)*k;return Math.abs(dy)+Math.abs(tp-P.pitch);};
  const spawn=(type,n,dist,spread)=>{const P=g.P;for(let i=0;i<n;i++){try{g.spawnEnemyAt(type,P.x-Math.sin(P.yaw)*dist+(i-(n-1)/2)*spread,0,P.z-Math.cos(P.yaw)*dist+(Math.random()-0.5)*spread);}catch(e){}}};
  const _fh=g.fireHook,_tf=g.tryFire,_gn=g.throwGrenade; g.fireHook=()=>{E('hook');_fh();}; g.tryFire=()=>{const w=g.WEAPONS[g.sw.cur].id;E(w);_tf();}; g.throwGrenade=()=>{E('nade');_gn();};
  const WI={mg:0,sniper:1,rocket:2,blade:3,boss:2,focus:0};
  const near=(r)=>{const a=alive();a.sort((p,q)=>Math.hypot(p.x-g.P.x,p.z-g.P.z)-Math.hypot(q.x-g.P.x,q.z-g.P.z));return a.find(e=>Math.hypot(e.x-g.P.x,e.z-g.P.z)<r);};
  function swing(kLook){const HK=g.HK;
    if(HK.state===2&&att<0)E('latch'); if(HK.state===0){att=-1; if(f-lastHook>12){ if(tries>0) g.P.yaw+=0.7; g.P.pitch=0.45; g.fireHook(); lastHook=f; tries++; }}
    else if(HK.state===2){ tries=0; if(att<0) att=f; look(HK.x,HK.y-8,HK.z,kLook);
      if(f-att>(S.hold||36)){ K('Space',true); setTimeout(()=>K('Space',false),30); att=-1; lastHook=f-6; } } }
  window.__bot.tick=()=>{window.__bot.frames++; if(g.state==='cards'){try{g.pickCard(0);}catch(e){}return;} if(g.state!=='play')return;
    f++; g.P.hp=100; window.__vt_f=window.__bot.frames; {const a=alive().length; if(a<lastAlive) for(let i=0;i<lastAlive-a;i++) E('kill'); lastAlive=a;} K('KeyW',true); g.WEAPONS.forEach(w=>{if(w.base>0){w.ammo=Math.max(w.ammo,1);w.reserve=w.resMax;}});
    const si=Math.floor(f/SEG), mode=plan[si%plan.length], inSeg=f%SEG;
    if(inSeg===0){ spawned=-1; focusUsed=false; if(mode!=='swing'){ try{g.selectWeapon(WI[mode]);}catch(e){} } else { try{g.selectWeapon(0);}catch(e){} } }
    if(mode==='swing'){ swing(0.06); const e=near(22); if(e&&f%4==0&&S.swingShoot){look(e.x,e.y+1.2,e.z,0.2);g.tryFire();} return; }
    // combat segment: spawn once, keep swinging lightly, aim and fire
    if(spawned<0){ spawned=f;
      if(mode==='rocket') spawn(S.crowd||'grunt',7,26,2.2);
      else if(mode==='sniper') spawn('grunt',3,45,6);
      else if(mode==='blade') spawn('runner',4,9,2.5);
      else if(mode==='boss') { spawn('boss',1,30,0); spawn('grunt',4,24,3); }
      else spawn(Math.random()<0.5?'runner':'grunt',5,20,3);
    }
    if(S.focus && !focusUsed && inSeg>20){ g.P.focus=100; try{g.startFocus();}catch(e){} focusUsed=true; }
    const e=near(mode==='sniper'?90:50);
    if(mode==='sniper'){ if(g.HK.state===2&&inSeg<SEG*0.25) swing(0.05);
      if(e){ try{g.setZoom(1);}catch(_){} const d=look(e.x,e.y+1.55,e.z,0.22); if(d<0.02&&inSeg%40==0) g.tryFire(); } else swing(0.06); return; }
    if(mode==='blade'){ if(e){ look(e.x,e.y+1,e.z,0.25); if(Math.hypot(e.x-g.P.x,e.z-g.P.z)<4&&inSeg%10==0) g.tryFire(); } else swing(0.06); return; }
    swing(0.04);
    if(e){ const d=look(e.x,e.y+(mode==='rocket'?0.3:1.2),e.z,0.2); if(d<0.06){ if(mode==='rocket'){ if(inSeg%45==0) g.tryFire(); } else if(f%3==0) g.tryFire(); } }
    if(S.nade && inSeg===60) try{g.throwGrenade();}catch(e){}
  };
}};
