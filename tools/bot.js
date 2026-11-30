try{Object.defineProperty(HTMLCanvasElement.prototype,'requestPointerLock',{value:undefined,configurable:true});}catch(e){}
window.__bot={frames:0,start(){
  const g=window.__grp; const K=(c,v)=>document.dispatchEvent(new KeyboardEvent(v?'keydown':'keyup',{code:c}));
  let f=0, lastHook=-99, hookAt=-99, ry=0;
  const fwd=()=>({x:-Math.sin(g.P.yaw),z:-Math.cos(g.P.yaw)});
  const aimAt=(x,y,z,k)=>{const P=g.P,c=g.camera.position; const ty=Math.atan2(-(x-c.x),-(z-c.z)); let dy=ty-P.yaw; dy=Math.atan2(Math.sin(dy),Math.cos(dy)); P.yaw+=dy*k; const d=Math.hypot(x-c.x,z-c.z); const tp=Math.atan2(y-c.y,d); P.pitch+=(tp-P.pitch)*k; return Math.abs(dy);};
  const alive=()=>g.enemies.filter(e=>!(e.dead||e.hp<=0));
  const nearest=()=>{let b=null,bd=1e9;for(const e of alive()){const d=Math.hypot(e.x-g.P.x,e.z-g.P.z);if(d<bd){bd=d;b=e;}}return [b,bd];};
  const swing=()=>{ K('KeyW',true);
    if(g.HK.state===0 && f-lastHook>18){ ry+= (ry===0?0:0.7); g.P.yaw+=ry?0.7:0; g.P.pitch=0.55; g.fireHook(); lastHook=f; hookAt=-99;}
    if(g.HK.state===2){ if(hookAt<0) hookAt=f; g.P.pitch+=(0.15-g.P.pitch)*0.1; if(f-hookAt>28){K('Space',true);setTimeout(()=>K('Space',false),40);hookAt=-99;} }
  };
  const spawnAhead=(type,n,dist,spread)=>{const F=fwd(),P=g.P;for(let i=0;i<n;i++){const s=(i-(n-1)/2)*spread;const x=P.x+F.x*dist-F.z*s,z=P.z+F.z*dist+F.x*s;try{g.spawnEnemyAt(type,x,g.P.y,z);}catch(e){}}};
  window.__bot.tick=()=>{ window.__bot.frames++; if(g.state==='cards'){try{g.pickCard(0);}catch(e){} return;} if(g.state!=='play') return;
    f++; g.P.hp=100;
    if(f<150){ swing(); return; }
    if(f===150){ K('KeyW',false); if(g.HK.state)K('Space',true),setTimeout(()=>K('Space',false),40); }
    if(f===160){ for(const e of alive()) try{g.killEnemy(e);}catch(x){} spawnAhead('grunt',6,16,1.6); g.selectWeapon(2); }
    if(f>165&&f<330){ const a=alive(); if(a.length){let cx=0,cz=0,cy=0;a.forEach(e=>{cx+=e.x;cz+=e.z;cy+=e.y});cx/=a.length;cz/=a.length;cy/=a.length; const d=aimAt(cx,cy+0.5,cz,0.3); if(d<0.05&&f%40===0) g.tryFire();} return; }
    if(f===330){ g.selectWeapon(0); spawnAhead('runner',5,20,3); }
    if(f>335&&f<560){ const [e,bd]=nearest(); K('KeyA',(f>>5)%2==0); K('KeyD',(f>>5)%2==1); if(e){const d=aimAt(e.x,e.y+1,e.z,0.35); if(d<0.08) g.tryFire();} if(f%70==0){K('Space',true);setTimeout(()=>K('Space',false),40);} return; }
    if(f===560){ K('KeyA',false);K('KeyD',false); ry=0; }
    if(f<760) { swing(); return; }
    K('KeyW',false);
  };
}};
