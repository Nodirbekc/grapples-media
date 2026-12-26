import asyncio, sys, json, os
from playwright.async_api import async_playwright
async def main(html, bot, out, secs, w, h, setup, pre):
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
        ctx = await b.new_context(viewport={"width":w,"height":h})
        await ctx.add_init_script(path="/home/claude/grapples-media/tools/vt60.js"); await ctx.add_init_script(path=bot)
        pg = await ctx.new_page()
        await pg.goto("file://"+html); await pg.wait_for_timeout(3000); await pg.add_style_tag(content="#hookHint,#lockHint,#radio,div[style*=\"top: 24%\"],div[style*=\"top:24%\"]{display:none!important}")
        await pg.evaluate(setup); await pg.wait_for_timeout(800)
        await pg.evaluate("window.__vt.on(); window.__bot.start()"); await pg.evaluate("window.__vt.step(%d)" % int(pre*60))
        res=[]
        for i in range(int(secs*60)):
            await pg.evaluate("window.__vt.step(1)")
            res.append(await pg.evaluate("(()=>{const c=window.__grp.camera.position;return [c.x,c.y,c.z]})()"))
        json.dump(res, open(out,"w")); await b.close()
a=sys.argv
asyncio.run(main(a[1],a[2],a[3],float(a[4]),int(a[5]),int(a[6]),open(a[7]).read(),float(a[8])))
