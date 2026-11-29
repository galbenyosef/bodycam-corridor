"""第一次玩的第一局固定只出爬行者。用法：python3 tests_first.py <index.html 的絕對路徑>"""
import sys
from playwright.sync_api import sync_playwright
U="file://"+sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    ctx=b.new_context(viewport={"width":640,"height":360}); pg=ctx.new_page(); errs=[]; pg.on("pageerror",lambda e: errs.append(str(e)))
    def load(q=""): pg.goto(U+q,timeout=180000); pg.wait_for_function("window.__dbg!==undefined",timeout=180000)
    ok=True
    def chk(n,c,i=""):
        global ok; ok&=bool(c); print(("PASS " if c else "FAIL ")+n,i,flush=True)
    # 把時間固定在會抽到「全部四種」(第 15 組) 的那一秒，這樣「第一次玩」和「玩過了」的結果一定不同
    FIX="(()=>{const d=window.__dbg;let s=1e9;while(d.comboAt(s)!==15)s++;const R=Date.now;Date.now=()=>s*1000;const c=d.pickCombo();Date.now=R;return c})()"
    load(); pg.evaluate("localStorage.clear()"); load()
    chk("F1 沒玩過 → 第一局是第 1 組（只有爬行者），即使當下時間會抽到第 15 組", pg.evaluate(FIX)==1 and pg.evaluate("window.__dbg.combo")==1 and pg.evaluate("window.__dbg.firstRun()")==True)
    chk("F2 只是打開頁面、還沒結束一局 → 重新整理後仍算第一次", pg.evaluate("localStorage.getItem('bc_played')") is None)
    load("?manual=1"); r=pg.evaluate("()=>{const d=window.__dbg;d.start();d.setFlash(true);d.P.z=-6;d.keys.KeyW=true;let n=0;while(d.G.state!=='dead'&&d.G.state!=='win'&&n++<3000){d.P.yaw=d.C.yaw=0;d.tick(1,1/60);}return [d.G.state,localStorage.getItem('bc_played')]}")
    chk("F3 結束一局（死亡）之後記下「玩過了」", r[0] in("dead","win") and r[1]=="1", r)
    load(); chk("F4 玩過之後 → 照時間抽，同一秒抽到第 15 組", pg.evaluate(FIX)==15 and pg.evaluate("window.__dbg.firstRun()")==False, pg.evaluate(FIX))
    load("?c=9"); pg.evaluate("localStorage.clear()"); load("?c=9"); chk("F5 網址指定 ?c=9 時不受影響", pg.evaluate("window.__dbg.combo")==9)
    print("errs",errs); b.close(); sys.exit(0 if ok and not errs else 1)
