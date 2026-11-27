import sys, json
from playwright.sync_api import sync_playwright
URL="file://" + __import__("os").path.abspath(__import__("os").path.join(__import__("os").path.dirname(__file__), "index.html")) + "?manual=1&pose=0,-0.4,0"
S=sys.argv[1]
RUN="""
(cfg)=>{ const d=window.__dbg; if(cfg.combo) d.setCombo(cfg.combo); else d.setType(cfg.type||0); for(const k in d.keys) d.keys[k]=false;
  d.P.x=cfg.x; d.P.z=cfg.z; d.P.yaw=d.C.yaw=(cfg.yaw||0)*Math.PI/180; d.setFlash(cfg.flash); if(cfg.lurker) d.setLurker.apply(null, cfg.lurker); if(cfg.pitch!==undefined) d.P.pitch=d.C.pitch=cfg.pitch*Math.PI/180; d.start();
  for(const k of (cfg.keys||[])) d.keys[k]=true;
  let homeMax=0; const h1=d.ACT[1]?[d.ACT[1].x,d.ACT[1].z]:null; let minD=1e9, states=new Set(), t=0, firstInvest=null, mAt3=null, jumps=0, badJump=0, minJumpD=1e9, pm=null, tOff=null, mA=null, stillMove=-1, pounce=false, farSum=0, farN=0, nearMax=0, breath0=null, maxBreath=0, standLunge=0;
  const wps=cfg.wps||null; let wi=0, tc=null;
  while(t<cfg.secs && (d.G.state==='play'||d.G.state==='dying'||d.G.state==='exit')){
    if(cfg.offAt!==undefined && t>=cfg.offAt) d.setFlash(false);
    if(cfg.stopAt!==undefined && t>=cfg.stopAt) for(const k in d.keys) d.keys[k]=false;
    if(wps){ const w=wps[wi]; const ex=w[0]-d.P.x, ez=w[1]-d.P.z, dist=Math.hypot(ex,ez);
      if(dist<0.25){ d.keys.KeyW=false; const hold = w[2]==='waitpass' && !(d.M.z > d.P.z+5); if(!hold && wi<wps.length-1) wi++; }
      else { d.P.yaw=Math.atan2(-ex,-ez); d.keys.KeyW=true; } }
    if(cfg.aim){ const ax=d.M.x-d.P.x, az=d.M.z-d.P.z; d.P.yaw=d.C.yaw=Math.atan2(-ax,-az);
      let mx=(-0.9-d.P.x)*2, mz=-1; const ml=Math.hypot(mx,mz); mx/=ml; mz/=ml; const f=-Math.sin(d.P.yaw)*mx-Math.cos(d.P.yaw)*mz, rr=Math.cos(d.P.yaw)*mx-Math.sin(d.P.yaw)*mz;
      d.keys.KeyW=f>0.3; d.keys.KeyS=f<-0.3; d.keys.KeyD=rr>0.3; d.keys.KeyA=rr<-0.3; }
    if(cfg.offAfterChase!==undefined){ if(tc===null && d.M.state==='chase') tc=t; if(tc!==null && t-tc>=cfg.offAfterChase){ d.setFlash(false); if(tOff===null) tOff=t; } }
    if(cfg.walkAfterOff!==undefined && tOff!==null && t-tOff>=cfg.walkAfterOff) d.keys.KeyW=true;
    pm=[d.M.x,d.M.z]; d.tick(1,1/60); t+=1/60;
    const md=Math.hypot(d.M.x-d.P.x,d.M.z-d.P.z); if(md<minD)minD=md; states.add(d.M.state);
    if(Math.hypot(d.M.x-pm[0],d.M.z-pm[1])>0.3){ jumps++; if(!(d.M.flk>0)||!d.flash) badJump++; if(md<minJumpD) minJumpD=md; }
    const mv=Math.hypot(d.M.x-pm[0],d.M.z-pm[1]);
    if(tOff!==null){ if(t-tOff>=0.4 && mA===null){ mA=[d.M.x,d.M.z]; stillMove=0; } if(mA && t-tOff<=4) stillMove=Math.max(stillMove,Math.hypot(d.M.x-mA[0],d.M.z-mA[1])); if(d.M.state==='chase' && !d.flash && t-tOff>0.5) pounce=true; }
    if(d.M.state==='chase' && d.M.alert<=0 && mv<=0.3){ if(d.M.lunge){ nearMax=Math.max(nearMax,mv*60); } else { farSum+=mv*60; farN++; if(md<4.0) standLunge++; } }
    if(h1) homeMax=Math.max(homeMax,Math.hypot(d.ACT[1].x-h1[0],d.ACT[1].z-h1[1]));
    if(breath0===null) breath0=d.breath; if(d.breath>maxBreath) maxBreath=d.breath;
    if(firstInvest===null && d.M.state!=='patrol') firstInvest=+t.toFixed(2);
  }
  return {end:d.G.state, combo:d.combo, act:d.ACT.map(m=>m.type), vis:d.MS.filter(m=>m.mon.visible).map(m=>m.type), killer:d.G.dM?d.G.dM.type:null, homeMax:+homeMax.toFixed(2), pos:d.ACT.map(m=>[+m.x.toFixed(1),+m.z.toFixed(1)]), why:d.LK.why||null, lkz:+d.LK.z.toFixed(2), door:+d.door.toFixed(2), type:d.type, nLurk:d.LKS.filter(l=>l.on).length, monVis:d.mon.visible, cause:d.G.cause||null, lk:d.LK.state, t:+t.toFixed(1), minD:+minD.toFixed(2), states:[...states], firstAlert:firstInvest, jumps, badJump, minJumpD:+minJumpD.toFixed(2), stillMove:+stillMove.toFixed(3), pounce, farAvg:+(farN?farSum/farN:0).toFixed(2), nearMax:+nearMax.toFixed(2), breath0:+(breath0||0).toFixed(2), maxBreath:+maxBreath.toFixed(2), P:[+d.P.x.toFixed(2),+d.P.z.toFixed(2)], M:[+d.M.x.toFixed(2),+d.M.z.toFixed(2)], wi};
}"""
T=[
 ("T1 關燈貼牆不動,牠走過去 → 存活", dict(x=0.9,z=-12,flash=False,secs=45), lambda r: r["end"]=="play" and r["minD"]<1.2 and r["states"]==["patrol"]),
 ("T2 [負向] 關燈站走廊正中間不動 → 被撞到", dict(x=0,z=-12,flash=False,secs=45), lambda r: r["end"]=="dead"),
 ("T3 開燈照到牠 → 衝過來抓到", dict(x=0,z=-8.5,yaw=0,flash=True,secs=16), lambda r: r["end"]=="dead" and "chase" in r["states"] and r["t"]<12),
 ("T4 開燈但背對 → 慢慢靠近(invest 非 chase 起手)", dict(x=0,z=-8.5,yaw=180,flash=True,secs=3), lambda r: r["end"]=="play" and r["states"]==["invest"] or r["states"]==["patrol","invest"]),
 ("T5 關燈直直走向牠 → 近距離被聽到抓到", dict(x=0,z=-0.4,yaw=0,flash=False,keys=["KeyW"],secs=40), lambda r: r["end"]=="dead"),
 ("T6 關燈跑步 → 遠距離就被聽到", dict(x=0,z=-0.4,yaw=0,flash=False,keys=["KeyW","ShiftLeft"],secs=6), lambda r: r["firstAlert"] is not None and r["firstAlert"]<4.5),
 ("T7 關燈繞右房間、等牠走過再出來 → 逃出", dict(x=0,z=-0.4,flash=False,secs=120,wps=[[0,-9],[2.6,-9],[2.6,-16.8,"waitpass"],[0.2,-16.8],[-0.2,-27],[-0.85,-27.6]]), lambda r: r["end"]=="win"),
 ("T8 躲房間裡但開著燈 → 牠會找進房間", dict(x=3.4,z=-11.2,yaw=90,flash=True,secs=70), lambda r: r["end"]=="dead"),
 ("T10 開燈被發現後立刻關燈站著不動(走廊中央) → 牠停下、走開、存活", dict(x=0,z=-3,yaw=0,flash=True,offAfterChase=0.4,secs=60), lambda r: r["end"]=="play" and "chase" in r["states"] and r["minD"]>2),
 ("T11 [負向] 被發現後不關燈 → 被抓", dict(x=0,z=-3,yaw=0,flash=True,secs=60), lambda r: r["end"]=="dead"),
 ("T12 衝刺 1.5 秒後才關燈 → 牠在面前停下、存活", dict(x=0.9,z=-3,yaw=0,flash=True,offAfterChase=1.5,secs=60), lambda r: r["end"]=="play" and "chase" in r["states"]),
 ("T13 關燈躡手躡腳貼左牆一路走到出口,和牠擦身而過 → 沒被聽到、逃出", dict(x=-0.9,z=-0.4,yaw=0,flash=False,keys=["KeyW","KeyC"],secs=60), lambda r: r["end"]=="win" and r["states"]==["patrol"] and r["minD"]<1.3),
 ("T14 [負向] 同一路線改用走的 → 擦身時被聽到(目前仍驚險走得掉,難度待定)", dict(x=-0.9,z=-0.4,yaw=0,flash=False,keys=["KeyW"],secs=60), lambda r: "invest" in r["states"]),
 ("T15 開燈照著牠(遠處)→ 燈會閃、牠趁閃黑跳近,且只在閃黑時跳、不跳進 2.5m 內", dict(x=0,z=-3,yaw=0,flash=True,secs=60), lambda r: r["jumps"]>=1 and r["badJump"]==0 and r["minJumpD"]>=2.5),
 ("T16 [負向] 全程關燈 → 牠完全不會瞬移", dict(x=0.9,z=-12,flash=False,secs=45), lambda r: r["jumps"]==0),
 ("T17 追逐節奏:遠處慢慢逼近(平均 <2 m/s),近了才猛撲(>4.4 m/s)", dict(x=0,z=-3,yaw=0,flash=True,secs=60), lambda r: r["end"]=="dead" and 0<r["farAvg"]<2.0 and r["nearMax"]>4.4),
 ("T18 被發現後關燈 → 0.4 秒內定住,之後 3.6 秒完全不動", dict(x=0,z=-3,yaw=0,flash=True,offAfterChase=1.0,secs=25), lambda r: r["end"]=="play" and 0<=r["stillMove"]<0.02),
 ("T19 [負向] 牠定住時用走的靠近 → 撲上來抓到", dict(x=0,z=-3,yaw=0,flash=True,offAfterChase=3.0,walkAfterOff=0.5,secs=30), lambda r: r["end"]=="dead" and r["pounce"]),
 ("T20 呼吸聲:遠處聽不到、牠經過身邊時很清楚", dict(x=0.9,z=-12,flash=False,secs=45), lambda r: r["breath0"]<0.05 and r["maxBreath"]>0.4),
 ("T21 天花板怪:關燈直直走、踩進地上那灘 → 牠掉下來", dict(x=0,z=-0.4,yaw=0,flash=False,keys=["KeyW"],lurker=[0,-6],secs=8), lambda r: r["end"]=="dead" and r["cause"]=="lurker" and r["P"][1]>-6.6),
 ("T22 [負向] 同一隻,貼牆繞過那灘 → 牠不動", dict(x=-0.9,z=-0.4,yaw=0,flash=False,keys=["KeyW"],lurker=[0,-6],secs=5), lambda r: r["end"]=="play" and r["lk"]=="wait" and r["P"][1]<-7.5),
 ("T23 天花板怪:抬頭用燈照到牠 → 牠掉下來", dict(x=0,z=-3,yaw=0,pitch=20,flash=True,lurker=[0,-6],secs=3), lambda r: r["end"]=="dead" and r["cause"]=="lurker" and r["t"]<1.5),
 ("T24 [負向] 同位置開燈平視、不抬頭 → 牠不動", dict(x=0,z=-3,yaw=0,pitch=0,flash=True,lurker=[0,-6],secs=3), lambda r: r["end"]=="play" and r["lk"]=="wait"),
 ("T25 [負向] 抬頭看牠但關著燈 → 牠不動", dict(x=0,z=-3,yaw=0,pitch=20,flash=False,lurker=[0,-6],secs=3), lambda r: r["end"]=="play" and r["lk"]=="wait"),
 ("B1 盲眼的:開著燈貼牆不動,牠走過去 → 沒事(牠看不到光)", dict(type=1,x=0.9,z=-12,yaw=0,flash=True,secs=45), lambda r: r["type"]==1 and r["end"]=="play" and r["states"]==["patrol"] and r["minD"]<1.2),
 ("B2 [負向] 盲眼的:用走的 → 7 公尺外就被聽到、被抓", dict(type=1,x=-0.9,z=-0.4,yaw=0,flash=False,keys=["KeyW"],secs=40), lambda r: r["end"]=="dead" and r["firstAlert"] is not None),
 ("B3 盲眼的:開著燈躡手躡腳貼牆走到出口 → 逃出", dict(type=1,x=-0.9,z=-0.4,yaw=0,flash=True,keys=["KeyW","KeyC"],secs=60), lambda r: r["end"]=="win" and r["states"]==["patrol"]),
 ("F1 怕光的:燈一直照著牠站著不動 → 牠靠不過來", dict(type=2,x=0,z=-3,yaw=0,flash=True,secs=40), lambda r: r["type"]==2 and r["end"]=="play" and r["minD"]>0.8),
 ("F2 [負向] 怕光的:關燈站著 → 被抓", dict(type=2,x=0,z=-3,yaw=0,flash=False,secs=30), lambda r: r["end"]=="dead"),
 ("F3 [負向] 怕光的:開燈但背對牠 → 被抓", dict(type=2,x=0,z=-3,yaw=180,flash=True,secs=30), lambda r: r["end"]=="dead"),
 ("M1 會動的那隻:開著燈走近 → 牠衝過來", dict(x=0,z=-0.4,yaw=0,flash=True,keys=["KeyW"],lurker=[0,-9,True],secs=10), lambda r: r["end"]=="dead" and r["cause"]=="lurker" and r["why"]=="rush" and r["P"][1]>-6),
 ("M2 [負向] 同一隻,關著燈貼牆走過去 → 牠不動", dict(x=-0.9,z=-0.4,yaw=0,flash=False,keys=["KeyW"],lurker=[0,-9,True],secs=8), lambda r: r["end"]=="play" and r["lk"]=="wait" and r["lkz"]==-9 and r["P"][1]<-11),
 ("M3 牠開始衝之後關燈 → 停在半路,人沒事", dict(x=0,z=-5,yaw=0,flash=True,offAt=0.7,lurker=[0,-9,True],secs=6), lambda r: r["end"]=="play" and r["lk"]=="wait" and -9<r["lkz"]<-5.7),
 ("M4 [負向] 不會動的那隻,開著燈平視走近貼牆繞過 → 牠不動", dict(x=-0.9,z=-0.4,yaw=0,flash=True,keys=["KeyW"],lurker=[0,-9],secs=8), lambda r: r["end"]=="play" and r["lk"]=="wait" and r["lkz"]==-9),
 ("C1 天花板局:三隻都在、沒有會走的怪物,站走廊中央不動 → 沒事", dict(type=3,x=0,z=-0.4,yaw=0,flash=False,secs=45), lambda r: r["type"]==3 and r["nLurk"]==3 and not r["monVis"] and r["end"]=="play"),
 ("F4 怕光的:燈一路對著牠、貼牆從牠旁邊擠過去、倒退走到出口 → 逃出", dict(type=2,x=-0.9,z=-0.4,yaw=0,flash=True,aim=True,secs=90), lambda r: r["end"]=="win" and r["minD"]<1.3),
 ("K2 兩種(爬行者+盲眼的):關燈不動 → 走廊那隻照常巡邏、右房間那隻守在原地", dict(combo=5,x=0.9,z=-3,flash=False,secs=30), lambda r: r["act"]==[0,1] and r["end"]=="play" and r["homeMax"]<0.3 and r["pos"][1]==[2.6,-13.0] and r["pos"][0][0]==0),
 ("K3 同一組:關燈用走的進右房間 → 被守在裡面的盲眼的抓到", dict(combo=5,x=2.6,z=-9.2,yaw=0,flash=False,keys=["KeyW"],secs=12), lambda r: r["end"]=="dead" and r["killer"]==1),
 ("K4 [負向] 只有爬行者時走同一條路 → 右房間是空的,不會死在裡面", dict(type=0,x=2.6,z=-9.2,yaw=0,flash=False,keys=["KeyW"],secs=4), lambda r: r["end"]=="play" and r["act"]==[0]),
 ("K5 三種會走的:開燈站在起點 → 三隻各在走廊/右房/左房,最後被其中一隻抓到", dict(combo=11,x=0,z=-0.4,yaw=0,flash=True,secs=60), lambda r: r["act"]==[0,1,2] and r["end"]=="dead" and r["killer"] in (0,1,2)),
 ("K6 全部四種:三隻會走的+天花板三隻都在場", dict(combo=15,x=0.9,z=-0.4,flash=False,secs=2), lambda r: r["act"]==[0,1,2] and r["vis"]==[0,1,2] and r["nLurk"]==3),
 ("R1 關燈貼牆一路跑向出口 → 爬行者聽到直接撲過來抓到", dict(x=-0.9,z=-0.4,yaw=0,flash=False,keys=["KeyW","ShiftLeft"],secs=30), lambda r: r["end"]=="dead" and r["killer"]==0 and "chase" in r["states"]),
 ("R2 [負向] 同一條路改成潛行 → 逃出(確認不是把路堵死)", dict(x=-0.9,z=-0.4,yaw=0,flash=False,keys=["KeyW","KeyC"],secs=60), lambda r: r["end"]=="win"),
 ("R3 跑到一半被聽到就停下不動 → 牠定住、不抓人", dict(x=0.9,z=-0.4,yaw=0,flash=False,keys=["KeyW","ShiftLeft"],stopAt=4.0,secs=20), lambda r: r["end"]=="play" and "chase" in r["states"]),
 ("T9 關燈躲房間柱子後不動 → 全程沒事", dict(x=4.9,z=-13.05,flash=False,secs=70), lambda r: r["end"]=="play" and r["states"]==["patrol"]),
]
with sync_playwright() as p:
    b=p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"])
    pg=b.new_page(viewport={"width":1280,"height":720}); errs=[]
    pg.on("console",lambda m: errs.append(m.text) if m.type=="error" else None); pg.on("pageerror",lambda e: errs.append("PAGEERROR "+str(e)))
    pg.goto(URL); pg.wait_for_function("window.__dbg!==undefined",timeout=60000)
    fails=0
    for name,cfg,ok in T:
        r=pg.evaluate(RUN,cfg); good=bool(ok(r)); fails+=0 if good else 1
        print(("PASS " if good else "FAIL ")+name+"  "+json.dumps(r,ensure_ascii=False))
    EXP={1:([0],0),2:([1],0),3:([2],0),4:([],3),5:([0,1],0),6:([0,2],0),7:([0],3),8:([1,2],0),9:([1],3),10:([2],3),11:([0,1,2],0),12:([0,1],3),13:([0,2],3),14:([1,2],3),15:([0,1,2],3)}
    got={}
    for k in range(1,16):
        r=pg.evaluate(RUN,dict(combo=k,x=0.9,z=-0.4,flash=False,secs=1)); got[k]=(r["act"],r["nLurk"]) if r["vis"]==r["act"] and r["combo"]==k else None
    good=all(got[k]==EXP[k] for k in EXP) and len(set(map(str,EXP.values())))==15; fails+=0 if good else 1
    print(("PASS " if good else "FAIL ")+"K1 十五組:每組在場的怪物種類都對、十五組互不相同  "+json.dumps(got))
    picks=pg.evaluate("()=>{const a=[];for(let s=0;s<240;s++)a.push(window.__dbg.comboAt(1700000000+s));return a}")
    size=lambda k: 1 if k<=4 else 2 if k<=10 else 3 if k<=14 else 4
    cnt=[sum(1 for k in picks if size(k)==n) for n in (1,2,3,4)]; good=cnt==[96,84,48,12] and sorted(set(picks))==list(range(1,16)); fails+=0 if good else 1
    print(("PASS " if good else "FAIL ")+"P1 抽選:240 個連續秒數 → 1/2/3/4 種 = 40/35/20/5%,十五組都抽得到  "+json.dumps(cnt)+" "+json.dumps(sorted(set(picks))))
    print("console errors:",len(errs), errs[:5]); b.close()
    print("TOTAL: %d/%d PASS"%(len(T)+2-fails,len(T)+2)); sys.exit(1 if fails or errs else 0)
