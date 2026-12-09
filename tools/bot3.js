try{Object.defineProperty(HTMLCanvasElement.prototype,'requestPointerLock',{value:undefined,configurable:true});}catch(e){}
window.__ev=[];window.__bot={frames:0,start(){
  const g=window.__grp,X=window.__grpx,S=window.__SCN||{};const K=(c,v)=>document.dispatchEvent(new KeyboardEvent(v?'keydown':'keyup',{code:c}));
  const E=t=>window.__ev.push([window.__bot.frames,t]);
  const P=g.P,HK=g.HK;
 let H=P.yaw, f=0, aimY=null, aimP=null, aimT=0, att=-1, lastAlive=0, mode='fly', combatT=0;
  const wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
  const turn=(ty,tp,rate)=>{const dy=wrap(ty-P.yaw);P.yaw+=Math.max(-rate,Math.min(rate,dy*0.12));P.pitch+=Math.max(-rate,Math.min(rate,(tp-P.pitch)*0.12));return Math.abs(dy)+Math.abs(tp-P.pitch);};
  const cam=()=>g.camera.position;
  const ray=(yaw,pitch,max)=>{const c=cam(),cp=Math.cos(pitch);const r=X.rayWorld(c.x,c.y,c.z,-Math.sin(yaw)*cp,Math.sin(pitch),-Math.cos(yaw)*cp,max);return {t:r.t,box:r.box};};
  function pickAnchor(){let best=null;
    for(let dy=-0.7;dy<=0.7;dy+=0.1)for(let p=0.25;p<=1.05;p+=0.1){const yaw=H+dy;const r=ray(yaw,p,70);
      if(!r.box||r.box==='ground'||r.t<14||r.t>62)continue; const hy=cam().y+Math.sin(p)*r.t;
      const sc=-Math.abs(dy)*1.6 + (hy-cam().y)*0.06 + Math.min(r.t,50)*0.03 + (hy>cam().y+8?1.5:-3); if(!best||sc>best.sc)best={yaw,p,sc};}
    return best;}
  const alive=()=>g.enemies.filter(e=>!(e.dead||e.hp<=0));
  const _fh=g.fireHook,_tf=g.tryFire; g.fireHook=()=>{E('hook');_fh();}; g.tryFire=()=>{E(g.WEAPONS[g.sw.cur].id);_tf();};
  window.__bot.tick=()=>{window.__bot.frames++; if(g.state==='cards'){try{g.pickCard(0);}catch(e){}return;} if(g.state!=='play')return;
    f++; if(f===1){{ const tall=X.boxes.filter(b=>b.maxY>28&&(b.maxX-b.minX)>6&&Math.hypot(b.cx-P.x,b.cz-P.z)<140).sort((a,b)=>b.maxY-a.maxY);
    const b=tall[(S.roof||0)%Math.max(1,tall.length)]; if(b){P.x=b.cx;P.z=b.cz;P.y=b.maxY+0.1;P.vx=P.vy=P.vz=0;} }} P.hp=100; K('KeyW',HK.state!==0||f>90); g.WEAPONS.forEach(w=>{if(w.base>0){w.ammo=Math.max(w.ammo,1);w.reserve=w.resMax;}});
    {const a=alive().length; if(a<lastAlive) for(let i=0;i<lastAlive-a;i++) E('kill'); lastAlive=a;}
    // heading follows velocity, avoids walls ahead
    const hv=Math.hypot(P.vx,P.vz); if(hv>0.08){const vy=Math.atan2(-P.vx,-P.vz); H+=wrap(vy-H)*0.02;}
    const ahead=ray(H,0,14); if(ahead.box&&ahead.box!=='ground'){const l=ray(H+0.8,0,30).t, r=ray(H-0.8,0,30).t; H+= (l>r?1:-1)*0.04;}
    // combat beats (smooth): every S.every frames, spawn targets ahead and shoot while flying
    if(S.combat && f%(S.every||420)===(S.every||420)-120 && alive().length<2){ const wi={mg:0,rocket:2,blade:3}[S.combat[(f/(S.every||420)|0)%S.combat.length]]; try{g.selectWeapon(wi);}catch(e){}
      for(let i=0;i<(wi===2?6:4);i++){try{g.spawnEnemyAt(wi===3?'runner':'grunt',P.x-Math.sin(H)*28+(i-2)*2.5,0,P.z-Math.cos(H)*28);}catch(e){}} combatT=110; }
    if(combatT>0){ combatT--; const a=alive().sort((p,q)=>Math.hypot(p.x-P.x,p.z-P.z)-Math.hypot(q.x-P.x,q.z-P.z))[0];
      if(a){const c=cam();const ty=Math.atan2(-(a.x-c.x),-(a.z-c.z)),tp=Math.atan2(a.y+1-c.y,Math.hypot(a.x-c.x,a.z-c.z)); const d=turn(ty,tp,0.06);
        const w=g.WEAPONS[g.sw.cur].id; const dist=Math.hypot(a.x-P.x,a.z-P.z);
        if(d<0.08){ if(w==='rocket'){if(f%40==0)g.tryFire();} else if(w==='blade'){if(dist<5&&f%12==0)g.tryFire();} else if(f%3==0)g.tryFire(); } }
    }
    if(HK.state===0){ att=-1;
      if(aimY===null||f-aimT>40){const a=pickAnchor(); if(a){aimY=a.yaw;aimP=a.p;aimT=f;} else {H+=0.03; aimY=null;}}
      if(aimY!==null){ const d=combatT>0?0:turn(aimY,aimP,0.045); if(d<0.05||combatT>0){ if(combatT>0){const c=cam();} g.fireHook(); aimY=null; } }
    } else if(HK.state===2){ if(att<0){att=f;E('latch');}
      const c=cam(); const tx=HK.x-c.x,tz=HK.z-c.z; const passed=(tx*P.vx+tz*P.vz)<0 && f-att>18 && (P.vy>0.02 || c.y>HK.y-2);
      if(combatT<=0){ const vy=hv>0.1?Math.atan2(-P.vx,-P.vz):H; turn(wrap(vy*0.7+H*0.3+ (wrap(H-vy)*0.0)), S.pitch!==undefined?S.pitch:-0.22, 0.03); }
      const wall=ray(P.yaw,P.pitch,7); if(wall.box&&wall.box!=='ground'&&f-att>10){H+=0.5;} if(passed||f-att>110||(wall.box&&wall.box!=='ground'&&wall.t<4)){ K('Space',true); setTimeout(()=>K('Space',false),30); try{X.releaseHook(true);}catch(e){} att=-1; }
    }
  };
}};
