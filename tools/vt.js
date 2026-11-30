(()=>{const FPS=30,STEP=1000/FPS; let vnow=performance.now(); const realRaf=window.requestAnimationFrame.bind(window); let q=[];
const pn=performance.now.bind(performance); let useV=false;
performance.now=()=>useV?vnow:pn();
window.requestAnimationFrame=cb=>{q.push(cb);return q.length;};
window.__vt={on(){useV=true;vnow=pn();}};
function pump(){ const cbs=q; q=[]; if(useV) vnow+=STEP; else vnow=pn(); const t=useV?vnow:pn(); for(const c of cbs){try{c(t);}catch(e){console.error(e);}} if(useV&&window.__bot&&window.__bot.tick) window.__bot.tick(); realRaf(pump);} realRaf(pump);
})();
