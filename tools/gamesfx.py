# Render the GAME'S OWN WebAudio sounds (v19+) for a recorded take, frame-accurate.
# The game page runs with AudioContext swapped for an OfflineAudioContext whose clock we drive,
# so every sound is exactly what a player hears in the browser (no stand-in synth).
# usage: python3 tools/gamesfx.py <game_rec.html> <take.mp4.ev.json> <out.wav> <seconds> [start_frame]
# game_rec.html must expose Sfx: window.__grpx={rayWorld,boxes,releaseHook,Sfx}
import asyncio, sys, json, base64, numpy as np
from scipy.io import wavfile
from playwright.async_api import async_playwright
SR = 48000
INIT = """
(()=>{const SR=%d,DUR=%f; class OAC extends OfflineAudioContext{constructor(){super(2,Math.ceil(SR*DUR),SR);} get currentTime(){return window.__simT||0;} get state(){return 'running';} resume(){return Promise.resolve();}}
window.AudioContext=OAC; window.webkitAudioContext=OAC;})();
"""
async def main(html, evf, out, dur, f0):
    ev = json.load(open(evf))
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist","--autoplay-policy=no-user-gesture-required"])
        pg = await (await b.new_context(viewport={"width":640,"height":360})).new_page()
        pg.on("pageerror", lambda e: print("ERR", e))
        await pg.add_init_script(INIT % (SR, dur + 2.5))
        await pg.goto("file://" + html); await pg.wait_for_timeout(2500)
        js = """async (a)=>{const [ev,f0,dur]=a; const X=window.__grpx, Sv=window.__grp.Save; Sv.data.sfx=true; Sv.data.music=false; window.__simT=0; X.Sfx.init(); X.Sfx.setMusic(false);
          const ctx=X.Sfx.ctx, S=X.Sfx.S, last={}; let ys=[];
          const map={hook:['hook'],latch:['attach'],rocket:['rocket'],kill:['kill'],nade:['throwG'],focus:['focusOn'],mg:['negev'],blade:['swing'],sniper:['awp'],fw:['fw']};
          for(const [fr,k] of ev){const t=(fr-f0)/60; if(t<0||t>=dur)continue;
            if(typeof k==='string'&&k[0]==='y'){ys.push([t,parseFloat(k.slice(1))]);continue;}
            if(k==='beacon'){window.__simT=t+0.01; S.ring&&S.ring(10); continue;}
            if(typeof k==='string'&&k.startsWith('ring')){window.__simT=t+0.01; S.ring&&S.ring(+k.slice(4)||1); continue;}
            const m=map[k]; if(!m)continue; if(k==='mg'&&t-(last.mg||-1)<0.06)continue; last[k]=t;
            window.__simT=t+0.01; m.forEach(n=>S[n]&&S[n]());
            if(k==='latch'){window.__simT=t+0.45; S.release&&S.release();}
            if(k==='rocket'){window.__simT=t+0.35; S.boom(1);} }
          // wind bed from the height samples (airspeed estimate)
          for(let i=1;i<ys.length;i++){const [t,y]=ys[i],[t0,y0]=ys[i-1]; const sp=y>4?0.35+Math.min(0.7,Math.abs(y-y0)/(t-t0)/40):0; window.__simT=t0+0.01; if(X.Sfx.wind){X.Sfx.wind(sp); window.__simT=t0+0.26; X.Sfx.wind(sp);}}
          const buf=await ctx.startRendering(); const L=buf.getChannelData(0),R=buf.getChannelData(1);
          const n=L.length, i16=new Int16Array(n*2); for(let i=0;i<n;i++){i16[2*i]=Math.max(-1,Math.min(1,L[i]))*32767;i16[2*i+1]=Math.max(-1,Math.min(1,R[i]))*32767;}
          let s=''; const u8=new Uint8Array(i16.buffer); for(let i=0;i<u8.length;i+=32768)s+=String.fromCharCode.apply(null,u8.subarray(i,i+32768)); return btoa(s);}"""
        b64 = await pg.evaluate(js, [ev, f0, dur])
        a = np.frombuffer(base64.b64decode(b64), dtype=np.int16).reshape(-1, 2)[: int(SR * dur)]
        pk = np.abs(a).max() or 1
        a = (a.astype(np.float32) * min(4.0, 0.89 * 32767 / pk)).clip(-32767, 32767).astype(np.int16)
        wavfile.write(out, SR, a); print("game sfx", out, len(ev), "events, peak", pk)
        await b.close()
a = sys.argv
asyncio.run(main(a[1], a[2], a[3], float(a[4]), int(a[5]) if len(a) > 5 else 0))
