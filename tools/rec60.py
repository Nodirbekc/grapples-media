import asyncio, sys, subprocess, time
from playwright.async_api import async_playwright
# rec60.py html bot.js out.mp4 seconds w h [setup_js]
async def main(html, bot, out, secs, w, h, setup, pre=2.5):
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
        ctx = await b.new_context(viewport={"width":w,"height":h})
        await ctx.add_init_script(path=__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"vt60.js")); await ctx.add_init_script(path=bot)
        pg = await ctx.new_page()
        pg.on("pageerror", lambda e: print("ERR", e))
        await pg.goto("file://"+html); await pg.wait_for_timeout(3000); await pg.add_style_tag(content="#hookHint,#lockHint,#radio,div[style*=\"top: 24%\"],div[style*=\"top:24%\"]{display:none!important}")
        await pg.evaluate(setup or "window.__grp.startEndless(1)")
        await pg.wait_for_timeout(800)
        await pg.evaluate("window.__vt.on(); window.__bot.start()"); await pg.evaluate("window.__vt.step(%d)" % int(pre*60))
        ff = subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","image2pipe","-framerate","60","-c:v","mjpeg","-i","-","-c:v","libx264","-preset","veryfast","-crf","16","-pix_fmt","yuv420p",out], stdin=subprocess.PIPE)
        n=int(secs*60); t0=time.time(); await pg.evaluate("window.__recF0=window.__bot.frames")
        for i in range(n):
            await pg.evaluate("window.__vt.step(1)")
            ff.stdin.write(await pg.screenshot(type="jpeg", quality=93))
            if i%600==0: print(i, round(time.time()-t0,1), flush=True)
        ff.stdin.close(); ff.wait()
        import json; ev=await pg.evaluate("window.__ev"); f0=await pg.evaluate("window.__recF0"); json.dump([[e[0]-f0,e[1]] for e in ev if e[0]>=f0], open(out+".ev.json","w"))
        print("done", n, "frames in", round(time.time()-t0,1), "s")
        await ctx.close(); await b.close()
a=sys.argv
asyncio.run(main(a[1], a[2], a[3], float(a[4]), int(a[5]), int(a[6]), a[7] if len(a)>7 else None, float(a[8]) if len(a)>8 else 2.5))
