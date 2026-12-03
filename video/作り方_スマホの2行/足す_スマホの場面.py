# もう出している説明動画の絵（video_v?.html）に、スマホの場面（＋ → プラグイン → フヤセルAI【◯◯】）を足した新しい版を作る（2026-12-02）
#   中身＝上ヒゲ銘柄の video_v2.html（本人がモックと下書き v3 で OK）のスマホの場面を、そのまま写す（名前と字幕の番号だけ変える）
#   使い方：py 足す_スマホの場面.py <作業フォルダ> <元の絵.html> <新しい絵.html> <足した2行の最初の字幕の番号（0から）> <名前（【】の中）>
#            [--3番の字 <右の大きな字の3番目>] [--3番の大きさ <px>] [--元の時間割 timeline_v1.json] [--新しい時間割 timeline_v2.json]
#            [--目印 plus2,plugin,erabi]（時間割の目印の名前＝足した2行の「プラス」「プラグイン」「選びます」・その画面で名前がもう使われていたら別の名前に）
#   輪の一覧＝上ヒゲ・踏み上げは「#ansA1」の行の前に足す（上ヒゲ v2 と同じ並び）。その行が無い画面は、一覧の先頭に足す（どの輪とも時刻が重ならない所）
#   字幕の番号＝足した2行の番号から後ろは +2（cs()・ce()・data-a・data-b）。足した2行の番号より前は変えない
#   ★新しい絵.html がもうあれば止まる（上書きしない）
import argparse, os, re

ap = argparse.ArgumentParser()
ap.add_argument('folder'); ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('ins', type=int); ap.add_argument('name')
ap.add_argument('--3番の字', dest='label3'); ap.add_argument('--3番の大きさ', dest='size3', type=int)
ap.add_argument('--元の時間割', dest='tl_src', default='timeline_v1.json'); ap.add_argument('--新しい時間割', dest='tl_dst', default='timeline_v2.json')
ap.add_argument('--目印', dest='marks', default='plus2,plugin,erabi')
ap.add_argument('--一覧の大きさ', dest='rowsize', type=int, help='スマホの一覧の「フヤセルAI【◯◯】」の行の字（ふだん18px・長い名前で枠にかかる時に小さく）')
A = ap.parse_args()
os.chdir(A.folder)
assert not os.path.exists(A.dst), 'もうある＝上書きしない: ' + A.dst
s = open(A.src, encoding='utf-8').read()
N, I = A.name, A.ins
L3 = A.label3 or N
# 3番目の字に「/」があれば2行にする（長い名前＝1行だとスマホの絵にかかる・字を小さくすると読めない）
L3H = ('<span class="ps3t">' + '<br>'.join(L3.split('/')) + '</span>') if '/' in L3 else L3
MP, MG, ME = A.marks.split(',')
PO = 'spO' if re.search(r'\bpO\b', s) else 'pO'   # 画面にもう pO があれば別の名前（新NISA枠の画面に pO があった）


def rep(a, b):
    global s
    assert s.count(a) == 1, ('目印が1つでない', a[:70], s.count(a))
    s = s.replace(a, b)


# 字幕の番号（足した2行から後ろは +2）
head, scr = s.split('<script>', 1)
scr = re.sub(r'\b(cs|ce)\((\d+)\)', lambda m: f"{m.group(1)}({int(m.group(2)) + 2 if int(m.group(2)) >= I else int(m.group(2))})", scr)
head = re.sub(r'data-(a|b)="(\d+)"', lambda m: f'data-{m.group(1)}="{int(m.group(2)) + 2 if int(m.group(2)) >= I else int(m.group(2))}"', head)
s = head + '<script>' + scr

# 題と頭書き
m = re.search(r'<title>(.*?) v(\d+)（説明動画の絵[^）<]*）</title>', s)   # 「（説明動画の絵・時間割 v1）」の形も
assert m, '題の形が違う'
new_v = re.search(r'_v(\d+)\.html$', A.dst).group(1)
rep(m.group(0), f'<title>{m.group(1)} v{new_v}（説明動画の絵）</title>')
c0 = s.index('<!-- ', s.index('</title>'))
s = s[:c0] + (f'<!-- ★v{new_v}（2026-12-02）＝使い方にスマホのアプリでの呼び出し方（＋ → プラグイン → {N}）の2行と、スマホの画面の絵を足した（本人の決め＝もう出している説明動画にも足す）。\n'
              f'     スマホの場面は上ヒゲ銘柄の video_v2.html（本人 OK）の写し。字幕の番号は {I + 1} 番（1から数えて）から後が +2。時間割＝{A.tl_dst}\n'
              '     iPhone の画面は未確認＝Android（本人の確かめ）の形。＋の中のほかの行は灰色の帯（中身を作らない）\n'
              '     （ここから下は前の版の頭書き）\n') + s[c0:]
rep(f"fetch('{A.tl_src}?v=' + Date.now())", f"fetch('{A.tl_dst}?v=' + Date.now())")

# 見た目
size3 = f'\n#ps3{{font-size:{A.size3}px}}' if A.size3 else ''
if A.rowsize:
    size3 += f'\n#pV2 #pRowU{{font-size:{A.rowsize}px}}'   # #pV2 .prow（18px）より強く
if '/' in L3:
    size3 += '\n#ps3{height:auto;min-height:76px;padding:6px 0}.ps3t{white-space:nowrap;line-height:1.15}'
rep('/* 赤い枠・指 */', '''/* スマホの画面（使い方の、足した2行の間だけ・右に出す。下の端 756＝字幕の帯より上） */
#ph{left:1522px;top:92px;width:360px;height:664px;background:#1b1b1b;border-radius:48px;padding:12px;box-shadow:0 22px 60px rgba(0,0,0,.22)}
#ph .scrn{position:relative;width:100%;height:100%;background:#fcfcfc;border-radius:38px;overflow:hidden}
.pnotch{position:absolute;left:50%;top:10px;width:90px;height:22px;margin-left:-45px;background:#1b1b1b;border-radius:11px}
.phd{position:absolute;left:0;right:0;top:46px;text-align:center;font-size:24px;font-weight:bold}
.pnote{position:absolute;right:18px;top:84px;font-size:14px;color:#6b6460}
.pmid{position:absolute;left:0;right:0;top:250px;text-align:center;font-size:24px;color:#333}
.ppill{position:absolute;left:12px;right:12px;bottom:20px;height:62px;border:1px solid #e3e3e3;border-radius:31px;background:#fff;display:flex;align-items:center;gap:8px;padding:0 9px;box-shadow:0 4px 14px rgba(0,0,0,.06)}
.ppl{width:44px;height:44px;border-radius:50%;background:#f1f1f1;display:flex;align-items:center;justify-content:center;font-size:30px;color:#333;flex:none}
.ptx{flex:1;font-size:18px;color:#aaa;white-space:nowrap;overflow:hidden}
.psend{width:42px;height:42px;border-radius:50%;background:#8d5cf6;display:flex;align-items:center;justify-content:center;flex:none}
#pChip{position:absolute;left:14px;bottom:94px;display:flex;align-items:center;gap:8px;background:#eef3ff;color:#3d63d6;font-weight:bold;font-size:17px;border-radius:16px;padding:6px 12px;white-space:nowrap;opacity:0}
.psheet{position:absolute;left:0;right:0;bottom:0;height:330px;background:#fff;border-radius:26px 26px 0 0;box-shadow:0 -10px 30px rgba(0,0,0,.14);padding:14px 16px;opacity:0}
.phandle{width:56px;height:6px;border-radius:3px;background:#ddd;margin:0 auto}
.pv{position:absolute;left:14px;right:14px;top:38px}
.prow{display:flex;align-items:center;gap:12px;height:56px;padding:0 10px;border-radius:12px;font-size:21px;white-space:nowrap}
.pic{display:block;width:30px;height:30px;border-radius:8px;background:#e6e6e6;flex:none}
.pbar{display:block;height:16px;border-radius:8px;background:#e4e4e4}
.pgt{margin-left:auto;font-size:28px;color:#999}
.ptl{font-size:22px;font-weight:bold;margin:0 0 6px 10px;height:34px}
#pV2{opacity:0}
#pV2 .prow{font-size:18px;gap:10px}
#ph .ic,#pChip b{width:28px;height:28px;border-radius:7px;background:#31be2d;color:#fff;font-size:17px;text-align:center;line-height:28px;font-weight:bold;flex:none}
#ripP{left:0;top:0;width:70px;height:70px;border-radius:50%;border:5px solid #c41818}
/* スマホの順番を大きな字で（スマホで動画を見ると、スマホの絵の中の字は小さすぎるため）＝押す所に合わせて赤くなる */
#pSteps{left:1228px;top:236px;width:280px}
.psr{display:flex;align-items:center;gap:14px;height:76px;font-size:40px;font-weight:bold;color:#b9b0a8;white-space:nowrap}
.psr b{width:56px;height:56px;border-radius:50%;background:#d3cbc3;color:#fff;font-size:30px;line-height:56px;text-align:center;flex:none}
.psr.cur{color:#c41818}.psr.cur b{background:#c41818}
.psr.done{color:#333}.psr.done b{background:#333}
.psa{height:34px;padding-left:16px}''' + size3 + '''
/* 赤い枠・指 */''')

# 絵の部品
ARW = '<div class="psa"><svg width="24" height="34" viewBox="0 0 24 34"><path d="M12 2 V28 M4 20 L12 30 L20 20" stroke="#c9bfb4" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div>'
rep('<div class="L" id="ring"></div>', f'''<!-- スマホの画面（足した2行）：＋ → プラグイン → {N} -->
<div class="L" id="ph"><div class="scrn">
  <div class="pnotch"></div><div class="phd">ChatGPT</div><div class="pnote">画面はイメージです</div>
  <div class="pmid">準備ができたらどうぞ。</div>
  <div id="pChip"><b>フ</b>フヤセルAI【{N}】</div>
  <div class="ppill"><span class="ppl" id="pPlus">＋</span><span class="ptx">質問してみましょう</span><span class="psend"><svg width="22" height="22" viewBox="0 0 30 30"><path d="M15 26 V5 M6 13 L15 4 L24 13" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></span></div>
  <div class="psheet" id="pSheet"><div class="phandle"></div>
    <div class="pv" id="pV1">
      <div class="prow"><i class="pic"></i><b class="pbar" style="width:120px"></b></div>
      <div class="prow"><i class="pic"></i><b class="pbar" style="width:92px"></b></div>
      <div class="prow"><i class="pic"></i><b class="pbar" style="width:140px"></b></div>
      <div class="prow" id="pRowPlug"><svg width="30" height="30" viewBox="0 0 30 30"><path d="M6 9 h6 a3 3 0 1 1 6 0 h6 v6 a3 3 0 1 0 0 6 v6 h-18 Z" fill="none" stroke="#444" stroke-width="2.2" stroke-linejoin="round"/></svg><span>プラグイン</span><span class="pgt">›</span></div>
    </div>
    <div class="pv" id="pV2">
      <div class="ptl">プラグイン</div>
      <div class="prow"><span class="ic">フ</span><span>フヤセルAI【PRO】</span></div>
      <div class="prow" id="pRowU"><span class="ic">フ</span><span>フヤセルAI【{N}】</span></div>
    </div>
  </div>
</div></div>
<div class="L" id="ripP"></div>
<div class="L" id="pSteps">
  <div class="psr" id="ps1"><b>1</b>「＋」</div>
  {ARW}
  <div class="psr" id="ps2"><b>2</b>プラグイン</div>
  {ARW}
  <div class="psr" id="ps3"><b>3</b>{L3H}</div>
</div>

<div class="L" id="ring"></div>''')

# 時刻と動き
d = re.search(r'let RINGS, CURP, CURV, CLICKS, T(, \w+)*;', s)   # 相場環境などは SCRA が無い
assert d and s.count(d.group(0)) == 1, '宣言の行が見つからない'
rep(d.group(0), d.group(0)[:-1] + ', P;')
PLINE = (f"  // スマホの画面（足した2行）＝出す・消す・＋を押す・プラグインを押す・{N}を押す\n"
         f"  P = {{ a: cs({I}) + .2, b: cs({I + 2}) - .4, plus: M.{MP} + .15, plug: M.{MG} + .45, pick: M.{ME} + .55 }};\n"
         "  if (!(P.a < P.plus && P.plus < P.plug && P.plug < P.pick && P.pick + .6 < P.b)) throw new Error('スマホの画面の時刻の順が崩れている ' + JSON.stringify(P));\n")
PRINGS = "['#pPlus', P.a + .35, P.plus + .25, 0, [8, 8]], ['#pRowPlug', P.plus + .45, P.plug + .15, 0, [6, 4]], ['#pRowU', P.plug + .35, P.pick + .15, 0, [6, 4]], ['#pChip', P.pick + .45, P.b, 0, [8, 6]],"
CMT = "  // [部品, 出す, 消す, 会話の中の部品＝見えている所で切る, 余白（無ければ16・[横, 縦]も可）]"
ANS = "           ['#ansA1', M.saishin - .3, M.kouho - .3, 1, [16, 4]],"
if s.count(CMT) == 1 and s.count(ANS) == 1:   # 上ヒゲ・踏み上げの形（上ヒゲ v2 と同じ並び）
    rep(CMT, PLINE + CMT)
    rep(ANS, "           " + PRINGS + "\n" + ANS)
else:                                          # ほかの画面＝輪の一覧の先頭に足す
    assert len(re.findall(r'\n  RINGS = \[', s)) == 1, '輪の一覧の始まりが1つでない'
    s = s.replace('\n  RINGS = [', '\n' + PLINE + '  RINGS = [' + PRINGS + '\n           ', 1)
assert s.count("['#pPlus', P.a + .35") == 1
rep("  S($('#br'), win(t, brA, brB, .5, .5) * (1 - jo), 0, (1 - eo((t - brA) / .6)) * 30);",
    f"  const {PO} = win(t, P.a, P.b, .4, .35);   // スマホの画面\n"
    f"  S($('#br'), win(t, brA, brB, .5, .5) * (1 - jo) * (1 - .45 * {PO}), 0, (1 - eo((t - brA) / .6)) * 30);")
rep("  // ---- 右の説明", f"""  // ---- スマホの画面（＋ → 下から一覧 → プラグイン → {N} → 入力欄の上に出る）
  S($('#ph'), {PO}, (1 - eo((t - P.a) / .5)) * 40, 0);
  S($('#pSteps'), {PO}, (1 - eo((t - P.a) / .5)) * 30, 0);
  {{ const st = [P.a + .35, P.plus + .45, P.plug + .35, 1e9];
    [1, 2, 3].forEach(i => {{ $('#ps' + i).className = 'psr' + (t >= st[i - 1] ? (t < st[i] ? ' cur' : ' done') : ''); }});
    if (t >= P.pick + .2) $('#ps3').className = 'psr cur'; }}
  S($('#pSheet'), win(t, P.plus + .12, P.pick + .2, .25, .2), 0, (1 - eo((t - P.plus - .12) / .3)) * 120);
  $('#pV1').style.opacity = (t < P.plug + .12 ? 1 : 1 - eo((t - P.plug - .12) / .15)).toFixed(3);
  $('#pV2').style.opacity = eo((t - P.plug - .12) / .2).toFixed(3);
  $('#pRowPlug').style.background = (t >= P.plug - .45 && t < P.plug + .12) ? '#f1f1f1' : 'transparent';
  $('#pRowU').style.background = (t >= P.pick - .45 && t < P.pick + .2) ? '#f1f1f1' : 'transparent';
  {{ const k = eo((t - P.pick - .3) / .3); S($('#pChip'), k, 0, (1 - k) * 10); }}
  $('#pPlus').style.filter = (t >= P.plus && t < P.plus + .25) ? 'brightness(.82)' : '';
  {{ let rp = -1, at = null; for (const [ct, s] of [[P.plus, '#pPlus'], [P.plug, '#pRowPlug'], [P.pick, '#pRowU']]) {{ const k = (t - ct) / .5; if (k >= 0 && k <= 1) {{ rp = k; at = s; }} }}
    if (at && {PO} > 0) {{ const r = rectOf(at), cx = at === '#pPlus' ? r.cx : r.x + 60; S($('#ripP'), (1 - rp) * {PO}, cx - 35, r.cy - 35, .3 + rp * 1.1); }} else $('#ripP').style.opacity = 0; }}
  // ---- 右の説明""")
with open(A.dst + '.tmp', 'w', encoding='utf-8', newline='\n') as f:
    f.write(s)
os.replace(A.dst + '.tmp', A.dst)
print('作った', A.dst, '・字幕の番号', sorted(set(int(x) for x in re.findall(r'\b(?:cs|ce)\((\d+)\)', s.split('<script>', 1)[1]))))
