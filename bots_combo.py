"""第 2 步：十五組怪物組合，各用一批固定打法的機器人玩家跑一遍，看哪幾組過得了關。
用法：python3 bots_combo.py <輸出.json>
機器人只會這裡寫的打法；「全部失敗」只代表沒找到過關方法，不代表無解。「有過」則是確定過得了。"""
import sys, json, os
from playwright.sync_api import sync_playwright
URL = "file://" + os.path.abspath(os.path.join(os.path.dirname(__file__), "index.html")) + "?manual=1&pose=0,-0.4,0"
RUN = r"""
(job)=>{ const d=window.__dbg, out=[]; const R0=Math.random;
  const mul=a=>()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};
  for(const b of job.bots) for(let seed=0; seed<job.seeds; seed++){
    Math.random=mul(1000+seed*77); d.setCombo(job.combo); for(const k in d.keys) d.keys[k]=false;
    d.P.x=b.side*0.9; d.P.z=-0.4; d.P.yaw=d.C.yaw=0; d.P.pitch=d.C.pitch=0; d.setFlash(b.light==='on'||b.light==='aim'); d.start();
    const F=d.MS[2].on?d.MS[2]:null, pat=d.ACT[0]&&d.ACT[0].type!==2?d.ACT[0]:null, lk=d.LKS.filter(l=>l.on), mover=lk.find(l=>l.mover)||null;
    // 路線：沿著一側的牆走；地上有黏液的地方換到另一側繞過去
    const side=(z0,z1)=>{ const w=[]; let s=b.side*0.9; const ls=lk.filter(l=>l.z<z0+1.6&&l.z>z1-1.6).sort((a,c)=>c.z-a.z);
      for(const l of ls){ if(Math.abs(l.x-s)<0.75){ w.push([s,l.z+1.7],[-s,l.z+1.0],[-s,l.z-1.0],[s,l.z-1.7]); } }
      return w.filter(p=>p[1]<z0&&p[1]>z1); };
    let wps;
    if(b.route==='room') wps=[...side(-0.4,-8.2),[0.9,-8.4],[1.3,-9],[2.6,-9],[3.5,-10.5],[3.5,-15.5],[2.6,-16.8,'wait'],[1.3,-16.8],[b.side*0.9,-17.6],...side(-17.6,-26.6),[-0.2,-27],[-0.85,-27.6]];
    else wps=[...side(-0.4,-26.6),[b.side*0.9,-26.5],[-0.2,-27],[-0.85,-27.6]];
    let wi=0,t=0,hold=0,minD=1e9;
    while(t<150 && (d.G.state==='play'||d.G.state==='dying'||d.G.state==='exit')){
      if(d.G.state==='play'){
        const fd=F?Math.hypot(F.x-d.P.x,F.z-d.P.z):99;
        let on=b.light==='on'||b.light==='aim'||(b.light.startsWith('aimNear')&&F&&fd<(b.light==='aimNear4'?4:7)&&d.segClear(d.P.x,d.P.z,F.x,F.z,.03));
        if(b.offMover&&mover&&Math.hypot(mover.x-d.P.x,mover.z-d.P.z)<6.5) on=false;
        d.setFlash(on);
        const aim=F&&on&&b.light!=='on';
        const w=wps[wi], ex=w[0]-d.P.x, ez=w[1]-d.P.z, dist=Math.hypot(ex,ez);
        d.keys.KeyW=d.keys.KeyS=d.keys.KeyA=d.keys.KeyD=false; d.keys.KeyC=b.gait==='sneak'; d.keys.ShiftLeft=b.gait==='run';
        if(dist<0.25){ const h=w[2]==='wait'&&pat&&!(pat.z>d.P.z+5)&&(hold+=1/60)<60; if(!h&&wi<wps.length-1) wi++; }
        else if(aim){ d.P.yaw=d.C.yaw=Math.atan2(-(F.x-d.P.x),-(F.z-d.P.z)); const cz=Math.max(-.5,Math.min(.5,ez)),cl=Math.hypot(ex,cz)||1,mx=ex/cl,mz=cz/cl,f=-Math.sin(d.P.yaw)*mx-Math.cos(d.P.yaw)*mz,r=Math.cos(d.P.yaw)*mx-Math.sin(d.P.yaw)*mz;
          d.keys.KeyW=f>0.3; d.keys.KeyS=f<-0.3; d.keys.KeyD=r>0.3; d.keys.KeyA=r<-0.3; }
        else { d.P.yaw=Math.atan2(-ex,-ez); d.keys.KeyW=true; }
      }
      d.tick(1,1/60); t+=1/60;
      for(const m of d.ACT){ const e=Math.hypot(m.x-d.P.x,m.z-d.P.z); if(e<minD)minD=e; }
    }
    out.push({bot:b.name, seed, end:d.G.state, t:+t.toFixed(1), killer:d.G.dM?d.G.dM.type:(d.G.cause==='lurker'?'L:'+(d.LKS.find(l=>l.state==='done'||l.state==='drop')||{}).why:null), at:[+d.P.x.toFixed(1),+d.P.z.toFixed(1)], minD:+minD.toFixed(2)});
  }
  Math.random=R0; return out; }"""
MASK = [1, 2, 4, 8, 3, 5, 9, 6, 10, 12, 7, 11, 13, 14, 15]
def bots(mask):
    lights = ["off", "on"] + (["aim", "aimNear", "aimNear4"] if mask & 4 else [])
    r = []
    for li in lights:
        for om in ([False, True] if (mask & 8 and li != "off") else [False]):
            for g in ("sneak", "walk", "run"):
                for route, side in (("wall", -1), ("wall", 1), ("room", 1)):
                    r.append(dict(name="%s%s/%s/%s%s" % (li, "+offMover" if om else "", g, route, "L" if side < 0 and route == "wall" else "R" if route == "wall" else ""), light=li, offMover=om, gait=g, route=route, side=side))
    return r
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    pg = b.new_page(viewport={"width": 640, "height": 360}); errs = []
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None); pg.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)))
    pg.goto(URL); pg.wait_for_function("window.__dbg!==undefined", timeout=60000)
    res = {}
    for k in range(1, 16):
        m = MASK[k - 1]; bl = bots(m); seeds = 3 if m & 8 else 1
        rs = pg.evaluate(RUN, dict(combo=k, bots=bl, seeds=seeds)); res[k] = rs
        byb = {}
        for r in rs: byb.setdefault(r["bot"], []).append(r)
        full = [n for n, v in byb.items() if all(x["end"] == "win" for x in v)]
        part = [n for n, v in byb.items() if any(x["end"] == "win" for x in v) and n not in full]
        print("combo %2d mask %2d  bots %2d x seeds %d  always-win %2d  sometimes-win %2d  fastest %s" % (k, m, len(bl), seeds, len(full), len(part), min([x["t"] for x in rs if x["end"] == "win"], default=None)), flush=True)
        json.dump(res, open(sys.argv[1], "w"), ensure_ascii=False)
    print("console errors:", len(errs), errs[:5]); b.close()
