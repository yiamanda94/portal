"""把跨年特效套到入口頁（index.html / office.html 共用）。用法：python3 ny_patch.py 檔案路徑"""
import sys

p = sys.argv[1]
s = open(p, encoding='utf-8').read()

def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a, s.count(a))
    s = s.replace(a, b)

CSS = """
/* ===== 跨年特效（2027/1/6 後自動關閉；全部綁「特效｜跨年」開關） ===== */
#fx{position:fixed;inset:0;width:100vw;height:100vh;pointer-events:none;z-index:50}
.nyrow{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:0 0 8px}
.ny{display:inline-flex;align-items:center;gap:8px;padding:5px 16px;border:0;border-radius:99px;font:900 14px "Noto Sans TC",sans-serif;letter-spacing:1px;color:#3a2a00;background:linear-gradient(90deg,#ffe066,#ffd43b,#fff3bf,#ffd43b);background-size:200% 100%;box-shadow:0 0 0 2px rgba(255,255,255,.35),0 6px 18px -6px rgba(255,200,0,.8);cursor:pointer;min-height:36px}
.ny b{font-size:18px}
.ny:focus-visible{outline:3px solid #fff;outline-offset:2px}
.cd{display:inline-flex;align-items:center;min-height:36px;padding:4px 14px;border-radius:99px;background:rgba(0,0,0,.22);color:#fff;font-weight:700;font-size:14px;font-variant-numeric:tabular-nums;white-space:nowrap}
.fx-on .ny{animation:shine 3s linear infinite}
@keyframes shine{to{background-position:-200% 0}}
.toast{position:fixed;left:50%;top:22px;transform:translate(-50%,-20px);opacity:0;z-index:60;max-width:min(92vw,520px);padding:14px 22px;border-radius:16px;background:#14161c;color:#ffe066;font-weight:900;font-size:17px;text-align:center;box-shadow:0 18px 40px -12px rgba(0,0,0,.5),0 0 0 2px #ffd43b;transition:opacity .3s,transform .3s;pointer-events:none}
.toast.show{opacity:1;transform:translate(-50%,0)}
.toast small{display:block;color:#fff;font-weight:500;font-size:13px;margin-bottom:2px;opacity:.8}
.fxbtn{border:0;background:var(--soft);color:var(--ink);font:700 14px "Noto Sans TC",sans-serif;min-height:38px;padding:0 14px;border-radius:10px;cursor:pointer}
.fxbtn[aria-pressed=true]{background:linear-gradient(90deg,#ffd43b,#ff922b);color:#2b1a00}
.fxbtn:focus-visible{outline:3px solid #3a86ff;outline-offset:2px}
/* 卡片：圖示彈跳＋金色流光邊框 */
.fx-on .card{position:relative}
.fx-on .card::after{content:"";position:absolute;inset:0;border-radius:inherit;pointer-events:none;padding:2px;background:linear-gradient(110deg,transparent 35%,#ffe066 50%,transparent 65%) 200% 0/250% 100% no-repeat;-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;opacity:0}
.fx-on .card:hover::after{opacity:1;animation:sweep 1.1s ease-out}
@keyframes sweep{from{background-position:200% 0}to{background-position:-100% 0}}
.fx-on .card:hover .top svg{animation:wiggle .7s ease-in-out}
@keyframes wiggle{0%,100%{transform:none}25%{transform:rotate(-8deg) scale(1.08)}50%{transform:translateY(-6px) rotate(6deg) scale(1.1)}75%{transform:rotate(-3deg)}}
/* 限時風格：黑金派對 */
[data-skin=gold]{color-scheme:dark;--bg:#0b1020;--ink:#f5f1e6;--mute:#b8b3a3;--card:#141a2e;--line:#2a3150;--soft:#1e2540;--hero:linear-gradient(120deg,#05070f 0%,#101a3a 55%,#2a1f05 100%);--acc:#ffc93c;--mono:1}
[data-skin=gold] .btn{color:#1a1300}
[data-skin=gold] .btn.alt{color:var(--c)}
@media(prefers-reduced-motion:reduce){.fx-on .ny,.fx-on .card:hover::after,.fx-on .card:hover .top svg{animation:none}}
"""
rep("</style>", CSS + "</style>")
rep('<p class="hi" id="hi">', '<div class="nyrow" id="nyrow"><button class="ny" id="ny" type="button" title="點我抽 2027 開運籤"><b>2027</b> 新年快樂・點我抽籤</button><span class="cd" id="cd" aria-live="off"></span></div>\n    <p class="hi" id="hi">')
# 黑金派對色票（放在夜間模式後面）
i = s.index('data-s="night"')
j = s.index('</button>', i) + len('</button>')
s = s[:j] + '\n      <button class="sw" data-s="gold"  title="黑金派對（跨年限定）" aria-label="黑金派對（跨年限定）" id="sw-gold" style="background:conic-gradient(#0b1020 0 50%,#ffc93c 50% 100%)"></button>' + s[j:]
rep('    <input id="q" type="search"', '    <div class="grp"><label>特效</label><button class="fxbtn" id="fxbtn" type="button" aria-pressed="true">跨年 開</button></div>\n    <input id="q" type="search"')

JS = r"""<canvas id="fx" aria-hidden="true"></canvas>
<div class="toast" id="toast" role="status"></div>
<script>
(() => {
  const NEWYEAR = new Date('2027-01-01T00:00:00+08:00').getTime();
  const END = new Date('2027-01-06T00:00:00+08:00').getTime();
  const root = document.documentElement;
  const $ = id => document.getElementById(id);
  const btn = $('fxbtn'), nyBtn = $('ny'), cdEl = $('cd'), hiEl = $('hi'), q = $('q'), toast = $('toast');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const season = Date.now() < END;
  let saved = null; try { saved = localStorage.getItem('portal-fx'); } catch (e) {}
  let on = season && (saved ? saved === '1' : !reduce);
  const origHi = hiEl.textContent, origPh = q.placeholder;

  // 季節過了：收掉跨年元素，黑金風格改回預設
  if (!season) {
    $('nyrow').style.display = 'none'; $('sw-gold').style.display = 'none'; btn.parentNode.style.display = 'none';
    if (root.getAttribute('data-skin') === 'gold') document.querySelector('.sw[data-s="fun"]').click();
    return;
  }

  // ---- 倒數計時 ----
  const p2 = n => String(n).padStart(2, '0');
  const tickCd = () => {
    const ms = NEWYEAR - Date.now();
    if (ms <= 0) { cdEl.textContent = '🎉 2027 正式啟航！'; return; }
    const t = Math.floor(ms / 1000), d = Math.floor(t / 86400), h = Math.floor(t % 86400 / 3600), m = Math.floor(t % 3600 / 60), sec = t % 60;
    cdEl.textContent = '距離 2027 還有 ' + (d ? d + ' 天 ' : '') + p2(h) + ':' + p2(m) + ':' + p2(sec);
  };
  tickCd(); setInterval(tickCd, 1000);

  // ---- 節慶問候、搜尋框輪播 ----
  const hr = new Date().getHours(), part = hr < 11 ? '早安' : hr < 14 ? '午安' : hr < 18 ? '午安' : '晚安';
  const GREET = [part + '！準備好迎接 2027 業績長紅了嗎？', '新年倒數中，今天也要加油！', part + '！2027 一起衝一波！', '跨年快樂！今天也順順利利'];
  const greet = GREET[Math.floor(Math.random() * GREET.length)];
  const PH = [origPh, '祝你 2027 找什麼都順順利利', '搜尋工具，例如：戰情表、打卡檢核'];
  let phI = 0;
  setInterval(() => { if (!on || document.activeElement === q) return; phI = (phI + 1) % PH.length; q.placeholder = PH[phI]; }, 4000);

  // ---- 畫布：游標軌跡、點擊煙火、頁首煙火、紙花、星光 ----
  const cv = $('fx'), cx = cv.getContext('2d');
  let W = 0, H = 0;
  const size = () => { const dpr = Math.min(2, window.devicePixelRatio || 1); W = innerWidth; H = innerHeight; cv.width = W * dpr; cv.height = H * dpr; cx.setTransform(dpr, 0, 0, dpr, 0, 0); };
  size(); addEventListener('resize', size);
  const COLORS = ['#ffd43b', '#ff6b6b', '#4dabf7', '#69db7c', '#f783ac', '#ffa94d', '#ffffff', '#b197fc'];
  const pick = () => COLORS[(Math.random() * COLORS.length) | 0];
  const rnd = (a, b) => a + Math.random() * (b - a);
  const P = [], rockets = [], conf = [], stars = [];
  const add = (x, y, vx, vy, life, r, c, g, kind) => { if (P.length < 900) P.push({ x, y, vx, vy, life, max: life, r, c, g, kind }); };
  const burst = (x, y, n) => { const c1 = pick(), c2 = pick();
    for (let i = 0; i < n; i++) { const a = Math.PI * 2 * i / n + rnd(-.05, .05), sp = rnd(1.5, 4.2);
      add(x, y, Math.cos(a) * sp, Math.sin(a) * sp, rnd(50, 80), rnd(1.4, 2.6), i % 3 ? c1 : c2, .045, 'spark'); } };
  const confetti = (x, y, n, spread) => { for (let i = 0; i < n; i++) conf.push({ x: x + rnd(-spread, spread), y, vx: rnd(-3, 3), vy: rnd(-7, -2), w: rnd(5, 9), h: rnd(3, 6), a: rnd(0, 6.28), va: rnd(-.2, .2), c: pick(), life: rnd(140, 220), burst: true }); };
  const launch = (tx, ty) => rockets.push({ x: tx + rnd(-30, 30), y: H + 10, tx, ty });

  let last = 0;
  addEventListener('pointermove', e => { if (!on) return; const t = performance.now(); if (t - last < 16) return; last = t;
    for (let i = 0; i < 2; i++) add(e.clientX, e.clientY, rnd(-.8, .8), rnd(-.4, 1.2), rnd(24, 40), rnd(1, 2.4), pick(), .03, 'trail'); }, { passive: true });
  addEventListener('pointerdown', e => { if (!on) return; if (e.target.closest('a,button,input,select,label')) return; burst(e.clientX, e.clientY, 46); });

  // ---- 開運籤 ----
  const LOTS = ['2027 巡店不塞車，業績一直衝 🚀', '新年好手氣，查核全滿分 ✨', '陳列一次到位，主管頻頻點頭', '訪頻天天達標，獎金月月入袋', '鋪貨順利、補貨及時，店家都說讚', '工作負荷剛剛好，準時下班沒煩惱', '數據一看就懂，開會五分鐘搞定', '大吉！2027 每個促案都達成'];
  let tt = 0;
  nyBtn.addEventListener('click', () => {
    const r = nyBtn.getBoundingClientRect();
    if (on) { confetti(r.left + r.width / 2, r.top + r.height / 2, 70, r.width / 3); burst(r.left + r.width / 2, r.top, 40); start(); }
    toast.innerHTML = '<small>2027 開運籤</small>' + LOTS[Math.floor(Math.random() * LOTS.length)];
    toast.classList.add('show'); clearTimeout(tt); tt = setTimeout(() => toast.classList.remove('show'), 3200);
  });

  const hero = document.querySelector('.hero');
  let nextAuto = 0, running = false;
  const tick = t => {
    cx.clearRect(0, 0, W, H);
    const hr2 = hero.getBoundingClientRect(), heroVis = hr2.bottom > 40;
    if (on && heroVis) {
      if (t > nextAuto) { launch(rnd(W * .15, W * .85), rnd(Math.max(30, hr2.top + 20), Math.max(60, hr2.top + hr2.height * .55))); nextAuto = t + rnd(1300, 2400); }
      // 頁首緩慢飄落的紙花
      if (conf.filter(c => !c.burst).length < 26 && Math.random() < .25) conf.push({ x: rnd(0, W), y: hr2.top - 10, vx: rnd(-.4, .4), vy: rnd(.6, 1.3), w: rnd(5, 8), h: rnd(3, 5), a: rnd(0, 6.28), va: rnd(-.08, .08), c: pick(), life: 9999, burst: false, floor: hr2.bottom });
      // 一閃一閃的星光
      if (stars.length < 14 && Math.random() < .08) stars.push({ x: rnd(0, W), y: rnd(hr2.top + 8, hr2.bottom - 8), ph: 0, sp: rnd(.03, .06), r: rnd(1.5, 3) });
    }
    // 煙火上升
    for (let i = rockets.length - 1; i >= 0; i--) { const k = rockets[i]; k.y += (k.ty - k.y) * .06 - 2; k.x += (k.tx - k.x) * .05;
      add(k.x, k.y, rnd(-.3, .3), rnd(.5, 1.2), 16, 1.6, '#ffe8a3', .01, 'trail');
      if (k.y <= k.ty + 4) { burst(k.x, k.y, 60); rockets.splice(i, 1); } }
    // 紙花
    for (let i = conf.length - 1; i >= 0; i--) { const c = conf[i];
      if (c.burst) { c.vx *= .98; c.vy = c.vy * .98 + .12; c.life--; } else { c.vx += rnd(-.03, .03); c.floor = hr2.bottom; }
      c.x += c.vx; c.y += c.vy; c.a += c.va;
      const gone = c.burst ? (c.life <= 0 || c.y > H + 20) : (c.y > c.floor || !on);
      if (gone) { conf.splice(i, 1); continue; }
      cx.save(); cx.globalAlpha = c.burst ? Math.min(1, c.life / 60) : .85; cx.translate(c.x, c.y); cx.rotate(c.a); cx.scale(1, Math.abs(Math.cos(c.a * 2)) * .8 + .2);
      cx.fillStyle = c.c; cx.fillRect(-c.w / 2, -c.h / 2, c.w, c.h); cx.restore(); }
    // 星光
    for (let i = stars.length - 1; i >= 0; i--) { const st = stars[i]; st.ph += st.sp; if (st.ph >= Math.PI || !on) { stars.splice(i, 1); continue; }
      const a = Math.sin(st.ph), r = st.r * (1 + a); cx.globalAlpha = a; cx.strokeStyle = '#fff6cc'; cx.lineWidth = 1.4;
      cx.beginPath(); cx.moveTo(st.x - r * 2, st.y); cx.lineTo(st.x + r * 2, st.y); cx.moveTo(st.x, st.y - r * 2); cx.lineTo(st.x, st.y + r * 2); cx.stroke();
      cx.fillStyle = '#fff'; cx.beginPath(); cx.arc(st.x, st.y, r * .5, 0, 6.283); cx.fill(); }
    // 火花與軌跡
    cx.globalCompositeOperation = 'lighter';
    for (let i = P.length - 1; i >= 0; i--) { const p = P[i]; p.vx *= .985; p.vy = p.vy * .985 + p.g; p.x += p.vx; p.y += p.vy; p.life--;
      if (p.life <= 0) { P.splice(i, 1); continue; }
      const a = p.life / p.max; cx.globalAlpha = a; cx.fillStyle = p.c; cx.beginPath(); cx.arc(p.x, p.y, p.r * (p.kind === 'spark' ? .6 + a * .6 : a + .3), 0, 6.283); cx.fill(); }
    cx.globalAlpha = 1; cx.globalCompositeOperation = 'source-over';
    if (on || P.length || rockets.length || conf.length || stars.length) requestAnimationFrame(tick); else { running = false; cx.clearRect(0, 0, W, H); }
  };
  const start = () => { if (!running) { running = true; requestAnimationFrame(tick); } };

  const show = () => {
    root.classList.toggle('fx-on', on);
    btn.setAttribute('aria-pressed', on); btn.textContent = on ? '跨年 開' : '跨年 關';
    hiEl.textContent = on ? greet : origHi;
    if (!on) q.placeholder = origPh;
    if (on) start();
  };
  btn.addEventListener('click', () => { on = !on; try { localStorage.setItem('portal-fx', on ? '1' : '0'); } catch (e) {} show(); });
  document.addEventListener('visibilitychange', () => { if (!document.hidden && on) start(); });
  show();
})();
</script>
</body>"""
rep("</body>", JS)
open(p, 'w', encoding='utf-8').write(s)
print('patched', p)
