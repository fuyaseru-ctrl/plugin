// 暴落リバウンドの表紙 v1＝はじめの題のカードを、ランチャーの表紙 v2（12/6 本人の決めで OK）と同じ行間で撮る（2026-12-07・ランチャーの shoot_cover_v2.js の写し・案A だけ）。使い方＝node shoot_cover_v1.js
const { chromium } = require('C:/Users/vioma/.claude/_mcp/node_modules/playwright-core');
const fs = require('fs');
const URL0 = 'http://127.0.0.1:47703/video_v1.html';
const m = { t1: 66, t2: 52, bar: 64 };   // ランチャーの案A＝行間 約1.5倍
const OUT = 'cover_v1.png';
(async () => {
  if (fs.existsSync(OUT)) throw new Error(OUT + ' はもうある＝上書きしない');
  const b = await chromium.launch({ channel: 'chrome', headless: true });
  const p = await (await b.newContext({ viewport: { width: 1920, height: 1080 } })).newPage();
  await p.goto(URL0 + '?v=' + Date.now());
  await p.waitForFunction(() => window.TL && window.render && window.READY, null, { timeout: 30000 });
  await p.addStyleTag({ content: `#introCard{padding-top:56px!important;padding-bottom:64px!important;height:auto!important;top:120px!important}
#introCard .t1{margin-top:${m.t1}px!important}
#introCard .t2{margin-top:${m.t2}px!important}
#introCard .bar{margin-top:${m.bar}px!important}` });
  await p.evaluate(() => window.render(0.8));
  await p.waitForTimeout(500);
  const box = await p.evaluate(() => {
    const r = document.getElementById('introCard').getBoundingClientRect();
    const t1 = document.querySelector('#introCard .t1');
    return { card: [Math.round(r.left), Math.round(r.right), Math.round(r.top), Math.round(r.bottom)], t1over: t1.scrollWidth > t1.clientWidth,
             sub: getComputedStyle(document.getElementById('sub')).opacity };
  });
  console.log(OUT, JSON.stringify(box));
  await p.screenshot({ path: OUT });
  await b.close();
})();
