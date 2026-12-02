// 踏み上げ狙いの表紙を撮る（2026-12-01）。予定表・塩漬けの表紙（確かめ_表紙_20261130\work\shoot_cover.js＝行間を広げた形・本人の決め）と同じ作り。
// 動画の頭の題のカード（#introCard）に行間の CSS を足し、0.8秒のコマを窓なしで撮る（動画そのものは変えない）。使い方＝node shoot_cover_v1.js
const { chromium } = require('C:/Users/vioma/.claude/_mcp/node_modules/playwright-core');
const fs = require('fs');
const URL0 = 'http://127.0.0.1:47666/video_v1.html';   // 作り方フォルダの中で py range_server.py 47666 .
const OUT = 'cover_v1.png';
const CSS = `#introCard{padding-top:56px!important;height:504px!important;top:120px!important}
#introCard .t1{margin-top:44px!important}
#introCard .t2{margin-top:34px!important}
#introCard .bar{margin-top:44px!important}`;
(async () => {
  if (fs.existsSync(OUT)) throw new Error(OUT + ' はもうある＝上書きしない');
  const b = await chromium.launch({ channel: 'chrome', headless: true });
  const p = await (await b.newContext({ viewport: { width: 1920, height: 1080 } })).newPage();
  await p.goto(URL0 + '?v=' + Date.now());
  await p.waitForFunction(() => window.TL && window.render && window.READY, null, { timeout: 30000 });
  await p.addStyleTag({ content: CSS });
  await p.evaluate(() => window.render(0.8));
  await p.waitForTimeout(500);
  const box = await p.evaluate(() => {
    const r = document.getElementById('introCard').getBoundingClientRect();
    const s = [...document.querySelectorAll('#introCard > *')].map(e => { const q = e.getBoundingClientRect(); return [e.className || e.tagName, Math.round(q.left), Math.round(q.right), Math.round(q.top), Math.round(q.bottom)]; });
    const t1 = document.querySelector('#introCard .t1');
    return { card: [Math.round(r.left), Math.round(r.right), Math.round(r.top), Math.round(r.bottom)], parts: s, t1over: t1.scrollWidth > t1.clientWidth, opacity: getComputedStyle(document.getElementById('introCard')).opacity };
  });
  console.log(JSON.stringify(box));
  await p.screenshot({ path: OUT });
  await b.close();
})();
