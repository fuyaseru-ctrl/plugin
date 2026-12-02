# 時間割（timeline_v2.json）と、間を入れた声（声_間入り_v2.wav）を作る＝上ヒゲ銘柄の説明動画 v2（2026-12-02・build_timeline_v1.py の写し）
# ★v2＝原稿_案3（スマホのアプリでの呼び出し方の2行を足した・本人の決め）。足した2行は 追加読み_スマホ\Otani_1 の声。ほかは v1 と同じ（通し読み＋差し替え_v3）
#   足した所の前後の間＝元の通し読みの「送信の矢印を押すだけ」→「その日の最新の値動きで」の間と同じ長さ。足した後だけ AFTER_INS 秒のばす（スマホの画面の絵を見る間）
# 声の元＝声_Otani_案2（通し読み・本人の決め＝Otani）。字幕の文＝原稿_案2.txt（章の分け目は【】の見出し）
# ★字幕1枚ずつの差し替え（差し替え_v3.json＝本人の耳で決めた4か所）＝字幕20・22・24・39（1から数えた番号）を試し読みの声に入れ替える
#   入れ替えた所の前後の間は、元の通し読みの間と同じ長さにする（元の文の間の無音の長さを測って、そのまま使う）
#   入れ替えた声の大きさを、元の同じ字幕の声と比べ、1dB 以上違えば、その切れ端だけ上げ下げしてそろえる
# 切る所＝章の頭の言葉の出だしの少し前〜章の終わりの言葉の後（無音を測って決める）→ 章の間はどこも同じ長さの間（STOP）
# 同じ声の切り出しが重なれば止まる（相場環境 v1 の「答えの、答えの最後」の二度聞こえを防ぐ点検）
import json, os, re, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FF = r"C:\Users\vioma\OneDrive\デスクトップ\Claudcode\王ディオ\_ffmpeg\ffmpeg.exe"
SR = 48000
SCRIPT = '原稿_案3.txt'
REPL_JSON = '差し替え_v3.json'
OUT_TL = 'timeline_v2.json'
OUT_WAV = '声_間入り_v2.wav'
STOP = 1.0     # 章の変わり目で声が止まる長さ（踏み上げと同じ）
LEAD = 0.9     # 最初の声の前
TAIL = 4.5     # 最後の声の後（終わりの画面と音楽が消える分）
PRE, POST = 0.12, 0.2   # 言葉の前後に残す余白
MATCH_DB = 1.0          # これ以上ずれていたら、差し替えた声の大きさをそろえる
SRC = {'A': '声_Otani_案2', 'INS': os.path.join('追加読み_スマホ', 'Otani_1')}
INS_AT = 11       # 足した2行の最初の字幕（原稿_案3 の 0 から数えた番号）
INS_N = 2
AFTER_INS = 0.8   # 足した2行の後にのばす間

chs, want = [], []
for raw in open(os.path.join(HERE, SCRIPT), encoding='utf-8').read().splitlines():
    s = raw.strip()
    m = re.match(r'#\s*【(.+?)】', s)
    if m:
        chs.append([m.group(1), len(want)]); continue
    if s and not s.startswith('#'):
        want.append(s.split('｜')[0].strip().rstrip('。、'))
NAMES = ['はじめに', '使い方', '上ヒゲとは', '上放れの2つの条件', '答えの中身', '銘柄も聞ける', 'まとめ']
assert [c[0] for c in chs] == NAMES, [c[0] for c in chs]
assert len(want) == 50, len(want)


def apos(gi):
    """原稿_案3 の字幕 gi が、通し読み（案2）の何番目か（足した行は None）"""
    return gi if gi < INS_AT else (None if gi < INS_AT + INS_N else gi - INS_N)

# 差し替え（json の番号は1から数えた字幕の番号 → 0 から数えた番号に）
RJ = json.load(open(os.path.join(HERE, REPL_JSON), encoding='utf-8'))
REPL = {}
for k, v in RJ.items():
    if k.startswith('_'):
        continue
    gi = int(k) - 1
    gi = gi if gi < INS_AT else gi + INS_N   # 案2の番号 → 案3の番号
    key = 'R%d' % gi
    SRC[key] = os.path.dirname(v['声'])
    REPL[gi] = key
assert sorted(REPL) == [21, 23, 25, 40], sorted(REPL)


def decode(path):
    raw = subprocess.run([FF, '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32)


# 声の元を読む
V = {}
for k, d in SRC.items():
    J = json.load(open(os.path.join(HERE, d, '時刻.json'), encoding='utf-8'))
    x = decode(os.path.join(HERE, d, '声.mp3'))
    hop = int(SR * 0.01)
    db = np.array([10 * np.log10(np.mean(x[i:i + 2 * hop] ** 2) + 1e-12) for i in range(0, len(x) - 2 * hop, hop)])
    ref = np.percentile(db[db > -70], 90)
    V[k] = dict(dir=d, S=J['captions'], AL=J['alignment'], dur=len(x) / SR, loud=db >= ref - 35, x=x)
# 差し替えの声は字幕1枚だけ・文が原稿の字幕と同じ
for gi, k in REPL.items():
    S = V[k]['S']
    assert len(S) == 1 and S[0]['text'].rstrip('。、') == want[gi], ('差し替えの声の字幕が原稿と違う', gi, [c['text'] for c in S])
# 通し読みの字幕が原稿と同じ
assert [c['text'].rstrip('。、') for c in V['A']['S']] == [w for g, w in enumerate(want) if apos(g) is not None], '通し読みの字幕が原稿と違う'
assert [c['text'].rstrip('。、') for c in V['INS']['S']] == want[INS_AT:INS_AT + INS_N], '足した声の字幕が原稿と違う'


def onset(k, t0, t1):
    L = V[k]['loud']; a, b = max(0, int(t0 / .01)), min(len(L) - 1, int(t1 / .01))
    idx = [i for i in range(a, b + 1) if L[i]]
    assert idx, ('言葉の出だしが見つからない', k, t0, t1)
    return idx[0] * .01


def offset(k, t0, t1):
    L = V[k]['loud']; a, b = max(0, int(t0 / .01)), min(len(L) - 1, int(t1 / .01))
    idx = [i for i in range(a, b + 1) if L[i]]
    assert idx, ('言葉の終わりが見つからない', k, t0, t1)
    return (idx[-1] + 2) * .01


def run_at(k, tt):
    """字幕の出だし tt のそばの、0.2秒以上続く無音のかたまり（始め・終わりの秒）"""
    Q = ~V[k]['loud']; c = int(tt / .01)
    runs = []
    for j in range(max(0, c - 80), min(len(Q), c + 30)):
        if not Q[j]: continue
        lo = hi = j
        while lo > 0 and Q[lo - 1]: lo -= 1
        while hi < len(Q) - 1 and Q[hi + 1]: hi += 1
        if (lo, hi) not in runs and (hi + 1 - lo) * .01 >= .2: runs.append((lo, hi))
    assert runs, ('文の間の無音が見つからない', k, tt)
    lo, hi = min(runs, key=lambda r: 0 if r[0] <= c <= r[1] else min(abs(r[0] - c), abs(r[1] - c)))
    return lo * .01, (hi + 1) * .01


def cut_of(k, sf, sl):
    """声 k の字幕 sf〜sl を切り出す所（始め・終わりの秒）"""
    S = V[k]['S']
    if sf > 0:
        lo, hi = run_at(k, S[sf]['start']); a = max(hi - PRE, (lo + hi) / 2)
    else:
        a = max(0, onset(k, max(0, S[sf]['start'] - .35), S[sf]['end']) - PRE)
    if sl + 1 < len(S):
        lo, hi = run_at(k, S[sl + 1]['start']); b = min(lo + POST, (lo + hi) / 2)
    else:
        b = min(V[k]['dur'], offset(k, S[sl]['start'], V[k]['dur']) + POST)
    return a, b


def speech_end(k, sl):
    """声 k の字幕 sl の言葉が終わる秒"""
    S = V[k]['S']
    if sl + 1 < len(S):
        return run_at(k, S[sl + 1]['start'])[0]
    return offset(k, S[sl]['start'], V[k]['dur']) - .02


def speech_start(k, sf):
    """声 k の字幕 sf の言葉が始まる秒"""
    S = V[k]['S']
    if sf > 0:
        return run_at(k, S[sf]['start'])[1]
    return onset(k, max(0, S[sf]['start'] - .35), S[sf]['end'])


def lufs(k, a, b):
    """声 k の a〜b 秒の大きさ（LUFS）"""
    r = subprocess.run([FF, '-hide_banner', '-nostats', '-i', os.path.join(HERE, V[k]['dir'], '声.mp3'),
                        '-af', f'atrim=start={a:.3f}:end={b:.3f},loudnorm=print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    j = json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr)[-1])
    return float(j['input_i'])


# 章を「声の元が同じ字幕のまとまり（切れ端）」に分ける
PIECES = []   # (章の番号, 声, 声の中の最初の字幕, 原稿の最初の字幕, 原稿の最後の字幕)
for j, (nm, f) in enumerate(chs):
    l = (chs[j + 1][1] if j + 1 < len(chs) else len(want)) - 1
    runs = []
    for gi in range(f, l + 1):
        k = REPL.get(gi) or ('A' if apos(gi) is not None else 'INS')
        if runs and runs[-1][0] == k and k in ('A', 'INS'):
            runs[-1][2] = gi
        else:
            runs.append([k, gi, gi])
    for k, g0, g1 in runs:
        PIECES.append((j, k, apos(g0) if k == 'A' else (g0 - INS_AT if k == 'INS' else 0), g0, g1))

# 差し替えた声の大きさを、元の同じ字幕と比べる
GAIN = {}
for gi, k in REPL.items():
    a0, b0 = speech_start('A', apos(gi)), speech_end('A', apos(gi))
    ra, rb = speech_start(k, 0), speech_end(k, 0)
    la, lr = lufs('A', a0, b0), lufs(k, ra, rb)
    d = round(la - lr, 2)
    GAIN[k] = d if abs(d) >= MATCH_DB else 0.0
    print(f'字幕{gi + 1}（{want[gi]}）元 {la:.1f} LUFS・差し替え {lr:.1f} LUFS → 差 {d:+.2f} dB → ' + ('そろえる' if GAIN[k] else 'そのまま'))
# 足した声＝前後の字幕（通し読みの INS_AT-1・INS_AT 番目）の大きさの平均と比べる
la = (lufs('A', speech_start('A', INS_AT - 1), speech_end('A', INS_AT - 1)) + lufs('A', speech_start('A', INS_AT), speech_end('A', INS_AT))) / 2
lr = lufs('INS', speech_start('INS', 0), speech_end('INS', INS_N - 1))
d = round(la - lr, 2)
GAIN['INS'] = d if abs(d) >= MATCH_DB else 0.0
print(f'足した2行 前後の平均 {la:.1f} LUFS・足した声 {lr:.1f} LUFS → 差 {d:+.2f} dB → ' + ('そろえる' if GAIN['INS'] else 'そのまま'))

segs, chapters, caps, t = [], [], [], 0.0
prev = None   # 直前の切れ端（章の番号, 声, 最後の字幕, 切り出しの終わり）
for n, (cj, k, sf, g0, g1) in enumerate(PIECES):
    sl = sf + (g1 - g0)
    a, b = cut_of(k, sf, sl)
    if prev is None:
        gap = LEAD
    elif prev[0] != cj:
        gap = round(STOP - PRE - POST, 3)   # 章の変わり目
    else:
        # 同じ章の中＝元の通し読みの、この2つの字幕の間の無音と同じ長さにする
        ref = apos(g0) if apos(g0) is not None else INS_AT   # 足した行の前＝通し読みの INS_AT 番目の前の間と同じ
        lo, hi = run_at('A', V['A']['S'][ref]['start'])
        trail = prev[3] - speech_end(prev[1], prev[2])
        lead = speech_start(k, sf) - a
        gap = round(max(.05, (hi - lo) - max(0, trail) - max(0, lead)) + (AFTER_INS if prev[1] == 'INS' else 0), 3)
    if prev is None or prev[0] != cj:
        gap_start = t
        if prev is not None:
            chapters[-1]['end_voice'] = round(t, 3)
        chapters.append(dict(name=NAMES[cj], first=g0, gap=gap, gap_start=round(t, 3), start=round(t + gap, 3), pieces=[]))
    t += gap
    o = t - a
    for i in range(g1 - g0 + 1):
        c = V[k]['S'][sf + i]
        caps.append(dict(i=g0 + i, text=want[g0 + i], start=round(max(c['start'], a) + o, 3), end=round(min(c['end'], b) + o, 3)))
    chapters[-1]['pieces'].append(dict(src=V[k]['dir'], first=g0, last=g1, start=round(t, 3), cut=[round(a, 3), round(b, 3)], gain=GAIN.get(k, 0.0)))
    chapters[-1]['last'] = g1
    segs.append((k, gap, a, b, o, sf, g0, g1))
    t += b - a
    prev = (cj, k, sl, b)
total = t + TAIL
for p, q in zip(segs, segs[1:]):
    if p[0] == q[0]:
        assert p[3] <= q[2] + 1e-6, ('同じ声の切り出しが重なる', p[0], round(p[3], 3), round(q[2], 3))
for j in range(len(chapters)):
    chapters[j]['end'] = round(chapters[j + 1]['gap_start'], 3) if j + 1 < len(chapters) else round(total, 3)
assert [c['i'] for c in caps] == list(range(len(want))), [c['i'] for c in caps]
# 同じ章の中で字幕の間が少しあく所（切れ端のつなぎ目）は、前の字幕を次の字幕まで出したままにする（字幕がちらつかない）
for c, d in zip(caps, caps[1:]):
    same = any(ch['first'] <= c['i'] and d['i'] <= ch['last'] for ch in chapters)
    if same and 0 < d['start'] - c['end'] < 1.8:   # v2＝足した行の後の、のばした間も字幕を出したまま
        c['end'] = d['start']


def word_at(word, gi):
    """字幕 gi（原稿の番号）の中で word を話し始める時刻（時間割の秒）"""
    k, _g, _a, _b, o, sf, g0, g1 = next(s for s in segs if s[6] <= gi <= s[7])
    S, AL = V[k]['S'], V[k]['AL']
    txt, st = ''.join(AL['characters']), AL['character_start_times_seconds']
    sk = sf + (gi - g0)
    s0 = S[sk]['start'] - .05
    i = txt.find(word)
    while i >= 0 and st[i] < s0:
        i = txt.find(word, i + 1)
    assert i >= 0 and st[i] < S[sk]['end'], (word, gi, S[sk]['text'])
    return round(st[i] + o, 3)


MARKS = {
    # 使い方（読みの字で探す＝送った読みの文）
    'plus': ('プラスから', 9), 'pick': ('選んで', 9), 'nani': ('何も打たずに', 10), 'arrow': ('矢印', 10), 'push': ('押すだけ', 10),
    # スマホのアプリ（足した2行）
    'sumaho': ('スマホ', 11), 'plus2': ('プラス', 12), 'plugin': ('プラグイン', 12), 'erabi': ('選びます', 12),
    'saishin': ('さいしん', 13), 'kouho': ('候補', 14), 'mittsu': ('みっつ', 15), 'kazu': ('かずを', 16),
    # 上ヒゲとは
    'hontai': ('ほんたい', 17), 'nobita': ('伸びた線', 17), 'uwahige': ('うわひげです', 18), 'takai': ('高い所まで', 19), 'oshi': ('おしもどされた', 19),
    'deta': ('出た場所', 20), 'agatta': ('あがったあとの', 21), 'soko': ('底値', 21),
    # 上放れの2つの条件
    'ue_ato': ('うわひげの後に', 22), 'nukete': ('上に抜けて', 22), 'uwabanare': ('ウワ場慣れ', 23), 'futatsu': ('ふたつの条件', 24),
    'itsuka': ('5日移動平均線', 25), 'yousen': ('ようせん', 26), 'dekidaka': ('できだか', 27), 'hitotsu': ('ひとつずつ', 28),
    # 答えの中身
    'chumoku': ('ちゅうもく', 29), 'card': ('カード', 30), 'dekidaka2': ('できだかや', 31), 'kaikata': ('かいかたと', 32),
    'handan': ('判断', 33), 'mikaku': ('みかくにん', 34), 'torikumu': ('とりくむなら', 35), 'kyou': ('今日やること', 36),
    # 銘柄も聞ける
    'meigara': ('銘柄名か', 38), 'okuru': ('送るだけ', 38), 'hizuke': ('ひづけごとの表', 39), 'jouken': ('うわば慣れの条件', 40), 'shirushi': ('しるし', 40),
    'kaikata2': ('かいかたと', 41), 'gazo': ('画像', 42), 'hatte': ('はって', 43), 'okutte': ('送っても', 43), 'yomitori': ('読み取り', 43),
    'bango': ('番号', 44), 'okureba': ('送れば', 44), 'tsuzuki': ('続き', 45),
    # まとめ
    'ue_nuke': ('うえにぬける', 46), 'issho': ('一緒に', 47),
}
marks = {k: word_at(w, gi) for k, (w, gi) in MARKS.items()}
# 言葉の時刻は、その字幕が出ている間にある（取り違えの点検）
for k, (w, gi) in MARKS.items():
    c = caps[gi]
    assert c['start'] - .3 <= marks[k] <= c['end'], ('言葉の時刻が字幕の外', k, w, gi, marks[k], c['start'], c['end'])

tl = dict(total=round(total, 3), fps=30, script=SCRIPT, replaced={str(g + 1): V[k]['dir'] for g, k in REPL.items()}, inserted={str(INS_AT + 1): V['INS']['dir'], str(INS_AT + 2): V['INS']['dir']},
          chapters=chapters, captions=caps, marks=marks)
txt = json.dumps(tl, ensure_ascii=False, indent=1)
tmp = os.path.join(HERE, OUT_TL + '.tmp')
with open(tmp, 'w', encoding='utf-8', newline='\n') as fh:
    fh.write(txt)
os.replace(tmp, os.path.join(HERE, OUT_TL))
if '--時刻だけ' in sys.argv:
    print('時間割だけ作り直した', round(total, 2), '秒'); sys.exit(0)

# 声：間（無音）＋切り出し、を順につなぐ（48kHz・モノラル）
ins, parts, labels = [], [], []
keys = list(SRC)
for k in keys:
    ins += ['-i', os.path.join(HERE, SRC[k], '声.mp3')]
idx = {k: i for i, k in enumerate(keys)}
for n, (k, gap, a, b, _o, _sf, _g0, _g1) in enumerate(segs):
    g = GAIN.get(k, 0.0)
    parts.append(f"aevalsrc=0:d={gap:.3f}:s=48000,aformat=sample_fmts=fltp:channel_layouts=mono[g{n}]")
    parts.append(f"[{idx[k]}:a]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=sample_fmts=fltp:channel_layouts=mono"
                 + (f",volume={g:.2f}dB" if g else '') + f"[s{n}]")
    labels += [f"[g{n}]", f"[s{n}]"]
parts.append(f"aevalsrc=0:d={TAIL:.3f}:s=48000,aformat=sample_fmts=fltp:channel_layouts=mono[tail]")
labels.append('[tail]')
fc = ';'.join(parts) + ';' + ''.join(labels) + f"concat=n={len(labels)}:v=0:a=1[out]"
out = os.path.join(HERE, OUT_WAV)
assert not os.path.exists(out), f'{OUT_WAV} はもうある＝消さずに止めた（別の名前で作り直す）'
tmpw = os.path.join(HERE, OUT_WAV.replace('.wav', '.tmp.wav'))
if os.path.exists(tmpw):
    os.remove(tmpw)
r = subprocess.run([FF, '-v', 'error'] + ins + ['-filter_complex', fc, '-map', '[out]', tmpw], capture_output=True, text=True, encoding='utf-8', errors='replace')
assert r.returncode == 0, r.stderr
os.replace(tmpw, out)
print('時間割', round(total, 2), '秒')
for c in chapters:
    print(' ', c['name'], '字幕', c['first'], '〜', c['last'], '扉', c['gap_start'], '話', c['start'], '〜', c['end'])
    for p in c['pieces']:
        if p['src'] != SRC['A']:
            print('     差し替え', p['src'], '字幕', p['first'] + 1, '話', p['start'], '大きさ', p['gain'], 'dB')
print('言葉の時刻', marks)
