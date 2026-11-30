import asyncio, sys, json
from playwright.async_api import async_playwright
async def main(html, out, secs, w, h):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
        ctx = await b.new_context(viewport={"width":w,"height":h}, record_video_dir=out, record_video_size={"width":w,"height":h})
        await ctx.add_init_script(path="/root/tools/vt.js"); await ctx.add_init_script(path="/root/tools/bot.js")
        pg = await ctx.new_page()
        await pg.goto("file://"+html); await pg.wait_for_timeout(3000)
        await pg.evaluate("window.__grp.Save.data.gfx && 0")
        await pg.evaluate("window.__grp.startEndless(1)")
        await pg.wait_for_timeout(800)
        await pg.evaluate("window.__vt.on(); window.__bot.start()")
        await pg.wait_for_timeout(5000); f0=await pg.evaluate("window.__bot.frames")
        await pg.wait_for_timeout(5000); f1=await pg.evaluate("window.__bot.frames")
        print("fps", (f1-f0)/5, "state", await pg.evaluate("window.__grp.state"), "en", await pg.evaluate("window.__grp.enemies.length"))
        #print(await pg.evaluate("(()=>{const e=window.__grp.enemies[0];return e?Object.keys(e).slice(0,25).join(','):'none'})()"))
        await pg.wait_for_timeout(int(secs*1000))
        await pg.screenshot(path=out+"/last.png")
        await ctx.close(); await b.close()
asyncio.run(main(sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])))
