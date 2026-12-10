// bot4 — "Spider-Man" pilot (owner 12-10: bot3 missed buildings, stayed near the ground, swings too short).
// * Every hook shot is PREDICTED with the game's own projectile physics (speed, gravity, life, ray per step),
//   so it only fires when the hook will really latch onto a building — no misses.
// * Picks anchors HIGH on tall buildings ahead (near roof edges), reels up, releases on the upswing with boost,
//   fires the next hook near the apex → roof-to-roof flight, staying high.
// * Smooth, rate-limited camera that looks along the flight and slightly down (shows the height).
// * Optional S.rocket: every S.every frames, while high, spawn a crowd on the street ahead and fire rockets down.
// Game copy must expose internals: window.__grpx={rayWorld,boxes,releaseHook};  (see tools/README.md)
try{Object.defineProperty(HTMLCanvasElement.prototype,'requestPointerLock',{value:undefined,configurable:true});}catch(e){}
window.__ev=[];window.__bot={frames:0,start(){
  const g=window.__grp,X=window.__grpx,S=window.__SCN||{};
  const K=(c,v)=>document.dispatchEvent(new KeyboardEvent(v?'keydown':'keyup',{code:c}));
  const E=t=>window.__ev.push([window.__bot.frames,t]);
  const P=g.P,HK=g.HK;
  const wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
  const cam=()=>g.camera.position;
  let nadeT=-1,H=P.yaw,f=0,att=-1,lastAlive=0,plan=null,planT=-99,airT=0,rocketT=0,lastHook=-99;
  const RATE=S.rate||0.035;
  const turn=(ty,tp,rate)=>{const dy=wrap(ty-P.yaw);P.yaw+=Math.max(-rate,Math.min(rate,dy*0.14));P.pitch+=Math.max(-rate,Math.min(rate,(tp-P.pitch)*0.14));return Math.abs(wrap(ty-P.yaw))+Math.abs(tp-P.pitch);};
  const dirOf=(yaw,p)=>{const cp=Math.cos(p);return [-Math.sin(yaw)*cp,Math.sin(p),-Math.cos(yaw)*cp];};
  // exact replica of fireHook()+tickHook() flight: returns {x,y,z,box} or null
  function sim(yaw,p){const c=cam(),d=dirOf(yaw,p),U=g.U||{hook:1},sp=2.8*Math.sqrt(U.hook);
    let x=c.x+d[0]*0.6,y=c.y+d[1]*0.6-0.1,z=c.z+d[2]*0.6,vx=d[0]*sp,vy=d[1]*sp,vz=d[2]*sp,life=Math.round(30*Math.sqrt(U.hook));
    for(let i=0;i<80;i++){const s=Math.hypot(vx,vy,vz);const r=X.rayWorld(x,y,z,vx/s,vy/s,vz/s,s);const t=r.t,b=r.box;
      if(b&&b!=='ground')return {x:x+vx/s*t,y:y+vy/s*t,z:z+vz/s*t,box:b};
      if(b==='ground')return null; x+=vx;y+=vy;z+=vz;vy-=0.02; if(--life<=0)return null;}
    return null;}
  function pickAnchor(){const c=cam();let best=null;
    const low=c.y<10;
    for(let dy=-0.75;dy<=0.751;dy+=0.075)for(let p=0.12;p<=1.15;p+=0.07){const yaw=H+dy;const h=sim(yaw,p);if(!h)continue;
      const dist=Math.hypot(h.x-c.x,h.z-c.z),up=h.y-c.y,toTop=h.box.maxY-h.y;
      if(dist<10||up<(low?6:(c.y>20?-4:2)))continue;
      // ahead of where we fly, high, close to the roof edge (so we pop over it), on a tall building, not too far
      if(toTop>3.5)continue;                       // only roof edges: reeling in pops us OVER the roof, never into a wall face
      const side=Math.abs(Math.abs(dy)-0.3);         // slightly to the side of the flight line → real pendulum swing, not a head-on pull
      let sc=-side*2.0 - Math.abs(dy)*0.8 + Math.min(up,22)*0.10 - Math.max(0,up-28)*0.15
             + Math.min(h.box.maxY,70)*0.03 - Math.abs(dist-34)*0.04 - toTop*0.2;
      if(!best||sc>best.sc)best={yaw,p,sc,h};}
    return best;}
  const alive=()=>g.enemies.filter(e=>!(e.dead||e.hp<=0));
  const _fh=g.fireHook,_tf=g.tryFire; g.fireHook=()=>{E('hook');_fh();}; g.tryFire=()=>{E(g.WEAPONS[g.sw.cur].id);_tf();};
  window.__bot.tick=()=>{window.__bot.frames++; if(g.state==='cards'){try{g.pickCard(0);}catch(e){}return;} if(g.state!=='play')return;
    f++;
    if(f===1){const tall=X.boxes.filter(b=>b.maxY>30&&(b.maxX-b.minX)>6&&Math.hypot(b.cx-P.x,b.cz-P.z)<160).sort((a,b)=>b.maxY-a.maxY);
      const b=tall[(S.roof||0)%Math.max(1,tall.length)]; if(b){P.x=b.cx;P.z=b.cz;P.y=b.maxY+0.1;P.vx=P.vy=P.vz=0;
        // face the most open direction
        let bo=0,bt=-1;for(let a=0;a<6.28;a+=0.2){const c=cam(),d=dirOf(a,-0.05),r=X.rayWorld(c.x,c.y,c.z,d[0],d[1],d[2],200);const t=r.box&&r.box!=='ground'?r.t:200; if(t>bt){bt=t;bo=a;}} P.yaw=H=bo; P.pitch=-0.3;}}
    P.hp=100; g.WEAPONS.forEach(w=>{if(w.base>0){w.ammo=Math.max(w.ammo,1);w.reserve=w.resMax;}});
    K('KeyW', f>30);
    {const a=alive().length; if(a<lastAlive) for(let i=0;i<lastAlive-a;i++) E('kill'); lastAlive=a;}
    const hv=Math.hypot(P.vx,P.vz); if(hv>0.1){const vy=Math.atan2(-P.vx,-P.vz); H+=wrap(vy-H)*0.03;}
    const c=cam(); if(f%30===0)E('y'+Math.round(c.y));
    // optional rocket beat: from height, crowd on the street ahead
    if(S.rocket && f>90 && f%(S.every||420)===0 && c.y>10 && rocketT<=0){try{g.selectWeapon(2);}catch(e){}
      const cr=S.crowd||['grunt'],ct=cr[Math.floor(f/(S.every||420))%cr.length]; const nC=ct==='boss'||ct==='colossus'?1:7;
      for(let i=0;i<nC;i++){try{g.spawnEnemyAt(ct==='mix'?['grunt','runner','tank'][i%3]:ct,P.x-Math.sin(H)*30+(i-3)*2.2,0,P.z-Math.cos(H)*30+((i*7)%5-2));}catch(e){}}
      if(nC===1)for(let i=0;i<4;i++){try{g.spawnEnemyAt('grunt',P.x-Math.sin(H)*26+(i-1.5)*3,0,P.z-Math.cos(H)*26);}catch(e){}}
      if(S.focus){try{P.focus=100;g.startFocus();E('focus');}catch(e){}}
      rocketT=S.rlen||150; nadeT=S.nade?40:-1;}
    if(nadeT>0&&--nadeT===0){try{P.gren=Math.max(P.gren,2);g.throwGrenade();E('nade');}catch(e){}}
    if(rocketT>0){rocketT--; const a=alive().sort((p,q)=>Math.hypot(p.x-P.x,p.z-P.z)-Math.hypot(q.x-P.x,q.z-P.z))[0];
      if(a){const ty=Math.atan2(-(a.x-c.x),-(a.z-c.z)),tp=Math.atan2(a.y+0.3-c.y,Math.hypot(a.x-c.x,a.z-c.z)); const d=turn(ty,tp,0.05); if(d<0.06&&rocketT%35===0)g.tryFire();}
      else rocketT=0; if(rocketT===0){try{g.selectWeapon(0);}catch(e){}} return;}
    if(HK.state===0){ att=-1; airT++;
      // look ahead & a bit down while flying (shows the drop)
      const want=P.vy>0.05?-0.12:-0.32;
      if(!plan||f-planT>25){plan=pickAnchor();planT=f;}
      if(plan){const d=turn(plan.yaw,plan.p,RATE*1.3);
        // fire near the apex (or when falling / low) once aimed; re-verify at the exact current aim
        const ready=(P.vy<0.12||c.y<12||airT>35) && f-lastHook>12;
        if(ready&&d<0.06){const h=sim(P.yaw,P.pitch); if(h&&h.y>c.y+2){g.fireHook();lastHook=f;plan=null;airT=0;} else plan=null;}
      } else {turn(H+0.05,want,RATE);H+=0.04;}
    } else if(HK.state===1){ turn(P.yaw,P.pitch,RATE);
    } else if(HK.state===2){ if(att<0){att=f;E('latch');}
      const tx=HK.x-c.x,tz=HK.z-c.z,hd=Math.hypot(tx,tz);
      // camera: along velocity, slightly down → feels like falling into the swing
      const vy=hv>0.1?Math.atan2(-P.vx,-P.vz):H; turn(vy, S.pitch!==undefined?S.pitch:-0.18, RATE);
      // anchor above us: zip all the way (the game auto-releases at the edge with an up-boost → we pop over the roof)
      const above=HK.y>c.y+2;
      const passed=!above && (tx*P.vx+tz*P.vz)<0 && f-att>15 && P.vy>0.02;
      const wall=X.rayWorld(c.x,c.y,c.z,P.vx/(hv+1e-6),0,P.vz/(hv+1e-6),4); const hitWall=wall.box&&wall.box!=='ground'&&wall.box!==plan&&c.y<HK.y-6&&hd>5;
      if(passed || f-att>170 || (hitWall&&f-att>8)){ try{X.releaseHook(true);}catch(e){} att=-1; airT=0; plan=null; }
    }
  };
}};
