"""語言檢查：七種語言的開始畫面文字都填得進去、依瀏覽器語言自動選對、死亡與過關畫面用對應語言。
用法：python3 tests_lang.py <截圖輸出資料夾>"""
import sys, os, json
from playwright.sync_api import sync_playwright
BASE = "file://" + os.path.abspath(os.path.join(os.path.dirname(__file__), "index.html")) + "?manual=1"
LANGS = ["zh-TW", "en", "ja", "fr", "es", "de", "zh-CN"]
DETECT = [(["zh-TW"], "zh-TW"), (["zh-HK"], "zh-TW"), (["zh"], "zh-TW"), (["zh-CN"], "zh-CN"), (["zh-Hans-SG"], "zh-CN"), (["en-US"], "en"), (["ja-JP"], "ja"), (["fr-CA"], "fr"), (["es-MX"], "es"), (["de-AT"], "de"),
          (["ko-KR"], "en"), (["ko-KR", "ja"], "ja"), (["pt-BR", "fr"], "fr")]
ok = fail = 0
def chk(name, cond, info=""):
    global ok, fail; ok += cond; fail += not cond; print(("PASS " if cond else "FAIL ") + name, info, flush=True)
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    pg = b.new_page(viewport={"width": 844, "height": 390}); errs = []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None); pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
    def load(q): pg.goto(BASE + q, timeout=120000); pg.wait_for_function("window.__dbg!==undefined", timeout=120000)
    seen = {}
    for l in LANGS:
        load("&lang=" + l)
        r = pg.evaluate("""()=>{const d=window.__dbg,T=d.L10N[d.LANG],g=i=>document.getElementById(i).textContent; const o={lang:d.LANG,html:document.documentElement.lang,start:g('ovS'),goal:g('tGoal'),tipPc:g('tTipPc'),tipPh:g('tTipPh'),pc:g('tPc'),ph:g('tPh'),rot:g('rot'),nb:document.querySelectorAll('#tPc b').length+document.querySelectorAll('#tPh b').length,empty:Object.keys(T).filter(k=>!T[k])};
          document.body.classList.add('touch'); const ov=document.getElementById('start'); o.overflow=[...ov.children].filter(e=>e.getBoundingClientRect().right>innerWidth+1||e.getBoundingClientRect().left<-1).map(e=>e.id); const last=[...ov.children].filter(e=>getComputedStyle(e).display!=='none').pop().getBoundingClientRect(); o.bottom=Math.round(last.bottom); o.top=Math.round(document.getElementById('ovT').getBoundingClientRect().top); return o;}""")
        T = pg.evaluate("window.__dbg.L10N[window.__dbg.LANG]")
        chk("L-" + l + " 開始畫面：語言正確、每格都有字、九個按鍵標籤、手機橫向 844x390 不超出畫面",
            r["lang"] == l and r["start"] == T["start"] and r["goal"] == T["goal"] and r["tipPc"] == T["tip_pc"] and r["tipPh"] == T["tip_ph"] and r["rot"] == T["rotate"] and r["nb"] == 9 and not r["empty"] and not r["overflow"] and r["top"] >= 0 and r["bottom"] <= 390 and T["pc_sneak"] in r["pc"] and T["ph_stick_desc"] in r["ph"],
            json.dumps({k: r[k] for k in ("lang", "html", "top", "bottom", "overflow", "empty")}, ensure_ascii=False))
        seen[l] = (r["start"], r["goal"], T["r_blind"])
        pg.wait_for_timeout(300); pg.screenshot(path=os.path.join(sys.argv[1], "lang_" + l + "_start.png"), timeout=180000)
        # 死亡畫面：盲眼的那組走路過去被抓，謎語要是這個語言的那一句
        d = pg.evaluate("""()=>{const d=window.__dbg; d.setCombo(2); d.start(); d.setFlash(false); let t=0; while(t<90&&d.G.state!=='dead'&&d.G.state!=='win'){ if(d.G.state==='play'){d.P.yaw=d.C.yaw=0; d.keys.KeyW=true;} d.tick(1,1/60); t+=1/60; } d.tick(90,1/60); document.getElementById('start').classList.remove('hide'); document.body.classList.add('touch');
          const g=i=>document.getElementById(i).textContent, bx=document.getElementById('ovS').getBoundingClientRect(); return {state:d.G.state,s:g('ovS'),h:g('ovH'),w:Math.round(bx.height),lh:parseFloat(getComputedStyle(document.getElementById('ovS')).lineHeight)||0,fs:parseFloat(getComputedStyle(document.getElementById('ovS')).fontSize)};}""")
        chk("L-" + l + " 死亡畫面：用這個語言、謎語是盲眼那一句、主要操作一行放得下", d["state"] == "dead" and d["s"] == T["dead"] and d["h"] == T["r_blind"] and 0 < d["w"] < d["fs"] * 2.2, json.dumps(d, ensure_ascii=False))
        pg.wait_for_timeout(300); pg.screenshot(path=os.path.join(sys.argv[1], "lang_" + l + "_dead.png"), timeout=180000)
    chk("L-all 七種語言的文字互不相同（沒有哪個語言漏翻、沿用別的語言）", len(set(seen.values())) == 7)
    for langs, want in DETECT:
        pg2 = b.new_page(viewport={"width": 640, "height": 360})
        pg2.add_init_script("Object.defineProperty(navigator,'languages',{get:()=>%s});Object.defineProperty(navigator,'language',{get:()=>%s});" % (json.dumps(langs), json.dumps(langs[0])))
        pg2.goto(BASE, timeout=120000); pg2.wait_for_function("window.__dbg!==undefined", timeout=120000)
        got = pg2.evaluate("window.__dbg.LANG"); pg2.close(); chk("D 瀏覽器語言 %s → %s" % (langs, want), got == want, got)
    pg2 = b.new_page(viewport={"width": 640, "height": 360}); pg2.add_init_script("Object.defineProperty(navigator,'languages',{get:()=>['ja-JP']});")
    pg2.goto(BASE + "&lang=de", timeout=120000); pg2.wait_for_function("window.__dbg!==undefined", timeout=120000); got = pg2.evaluate("window.__dbg.LANG"); pg2.close()
    chk("D 網址 ?lang=de 蓋過瀏覽器語言 ja", got == "de", got)
    print("console errors:", len(errs), errs[:5]); b.close()
print("TOTAL: %d/%d PASS" % (ok, ok + fail)); sys.exit(1 if fail or errs else 0)
