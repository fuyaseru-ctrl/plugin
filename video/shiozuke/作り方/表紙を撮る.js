// 行間を広げた表紙を撮る（2026-11-30・表紙の絵だけ＝動画は変えない）。使い方＝node shoot_cover.js
const { chromium } = require('C:/Users/vioma/.claude/_mcp/node_modules/playwright-core');
const BASE = 'http://127.0.0.1:47699/';
// 2026-11-30 本人の決め＝表紙だけ行間を広げる（動画の頭のカードは今のまま）。動画の作り方の video_vN.html の 0.8 秒のコマに下の CSS を足して撮り、1280x720 に縮めた
const JOBS = [
  ['作業_プラグイン動画_塩漬け_20261130/video_v2.html', 'cover_shiozuke.png'],
  ['作業_プラグイン動画_予定表_20261130/video_v6.html', 'cover_events.png'],
];
const CSS = `#introCard{padding-top:56px!important;height:504px!important;top:120px!important}
#introCard .t1{margin-top:44px!important}
#introCard .t2{margin-top:34px!important}
#introCard .bar{margin-top:44px!important}`;
(async () => {
  const b = await chromium.launch({ channel: 'chrome', headless: true });
  for (const [path, out] of JOBS) {
    const p = await (await b.newContext({ viewport: { width: 1920, height: 1080 } })).newPage();
    await p.goto(BASE + path.split('/').map(encodeURIComponent).join('/') + '?v=' + Date.now());
    await p.waitForFunction(() => window.TL && window.render, null, { timeout: 30000 });
    await p.addStyleTag({ content: CSS });
    await p.evaluate(() => window.render(0.8));
    await p.waitForTimeout(500);
    const box = await p.evaluate(() => { const r = document.getElementById('introCard').getBoundingClientRect(); const s = [...document.querySelectorAll('#introCard > *')].map(e => { const q = e.getBoundingClientRect(); return [e.className || e.tagName, Math.round(q.top), Math.round(q.bottom)]; }); return { card: [Math.round(r.top), Math.round(r.bottom)], parts: s }; });
    console.log(out, JSON.stringify(box));
    await p.screenshot({ path: out });
  }
  await b.close();
})();
