// 権利取りの表紙 v1＝題のカード（0.8秒）を撮る（2026-12-11・ランチャーの shoot_cover_v2.js の案A＝行間 約1.5倍の写し＝暴落リバウンドと同じ形）
// cover_plain＝行間そのまま（v1b の0.8秒のコマと同じかを確かめる用）／cover_v1a＝表紙に使う形。使い方＝node shoot_cover_v1.js（配り口 range_server.py 47704 が動いている時）
const { chromium } = require('C:/Users/vioma/.claude/_mcp/node_modules/playwright-core');
const fs = require('fs');
const URL0 = 'http://127.0.0.1:47704/video_v1.html';
const PLANS = {
  cover_plain: null,
  cover_v1a: { t1: 66, t2: 52, bar: 64 },
};
(async () => {
  const b = await chromium.launch({ channel: 'chrome', headless: true });
  for (const [name, m] of Object.entries(PLANS)) {
    const OUT = name + '.png';
    if (fs.existsSync(OUT)) throw new Error(OUT + ' はもうある＝上書きしない');
    const p = await (await b.newContext({ viewport: { width: 1920, height: 1080 } })).newPage(); // 許可: 画面なしで自分が立てた Chrome（本人の窓ではない）
    await p.goto(URL0 + '?v=' + Date.now());
    await p.waitForFunction(() => window.TL && window.render && window.READY, null, { timeout: 30000 });
    if (m) {
      await p.addStyleTag({ content: `#introCard{padding-top:56px!important;padding-bottom:64px!important;height:auto!important;top:120px!important}
#introCard .t1{margin-top:${m.t1}px!important}
#introCard .t2{margin-top:${m.t2}px!important}
#introCard .bar{margin-top:${m.bar}px!important}` });
    }
    await p.evaluate(() => window.render(0.8));
    await p.waitForTimeout(500);
    const box = await p.evaluate(() => {
      const r = document.getElementById('introCard').getBoundingClientRect();
      const s = [...document.querySelectorAll('#introCard > *')].map(e => { const q = e.getBoundingClientRect(); return [e.className || e.tagName, Math.round(q.top), Math.round(q.bottom)]; });
      const t1 = document.querySelector('#introCard .t1');
      return { card: [Math.round(r.left), Math.round(r.right), Math.round(r.top), Math.round(r.bottom)], parts: s, t1over: t1.scrollWidth > t1.clientWidth };
    });
    console.log(name, JSON.stringify(box));
    await p.screenshot({ path: OUT });
    await p.close();
  }
  await b.close();
})();
