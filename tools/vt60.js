(()=>{const STEP=1000/60; let vnow=0; const realRaf=window.requestAnimationFrame.bind(window); let q=[]; const pn=performance.now.bind(performance); let useV=false;
performance.now=()=>useV?vnow:pn();
const rDate=Date.now.bind(Date); let d0=0; Date.now=()=>useV?d0+vnow:rDate();
window.requestAnimationFrame=cb=>{q.push(cb);return q.length;};
function run(t){const cbs=q;q=[];for(const c of cbs){try{c(t);}catch(e){console.error(e);}}}
window.__vt={on(){useV=true;vnow=pn();d0=rDate()-vnow;},step(n){for(let i=0;i<n;i++){vnow+=STEP;run(vnow);if(window.__bot&&window.__bot.tick)window.__bot.tick();}return window.__grp?window.__grp.state:'';}};
function pump(){ if(!useV) run(pn()); realRaf(pump);} realRaf(pump);
})();
