# 下書き_v1b.mp4 を作る（v1 の映像の、カードの中の枠が中身より先に出る所を直した映像で）（干支銘柄の説明動画 v1・声 声_間入り_v1〔Satomi＋えとの差し替え5つ〕・音楽 BGM_v1〔128.56秒〕・上ヒゲの mix_v3.py の写し・2026-12-04）
# 混ぜ方は上ヒゲ（11/07 の完成品）と同じ：
#   ピアノ -18.5dB・声が出ている間だけ下げる（sidechaincompress threshold 0.03・ratio 6・attack 15・release 350＝odio.py 合わせる と同じ）
#   → 全体を同じだけ上げて、上限 -3dB（0.7079）で山だけ抑える（alimiter level=false＝勝手に持ち上げない）→ AAC 192k
# ★声の大きさをそろえてから混ぜる＝Satomi（声_間入り_v1）は上ヒゲの Otani（声_間入り_v2・-17.84 LUFS）より大きい
#   → 声だけを上ヒゲと同じ大きさ（REF_VOICE）にしてから、同じ音楽の大きさで混ぜる＝声と音楽の釣り合い・音楽の下がり方を上ヒゲと同じにする
# ★全体の上げ幅は一度混ぜて測り、目標の大きさ（-15.3 LUFS＝11/07 の完成品と同じ）との差にする
import json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
FF = r"C:\Users\vioma\OneDrive\デスクトップ\Claudcode\王ディオ\_ffmpeg\ffmpeg.exe"
VIDEO, VOICE, BGM = '下書き_v1b_映像.mp4', '声_間入り_v1.wav', os.path.join('BGM_v1', 'A_ピアノ.wav')
OUT = '下書き_v1b.mp4'
TARGET = -15.3
BGM_DB = -18.5
REF_VOICE = -17.84   # 上ヒゲの 声_間入り_v2.wav（2026-12-04 測った）
os.chdir(HERE)
assert not os.path.exists(OUT), f'{OUT} はもうある＝消さずに止めた（別の名前で作り直す）'
for f in (VIDEO, VOICE, BGM):
    assert os.path.exists(f), f


def measure(args):
    r = subprocess.run([FF, '-hide_banner', '-nostats', *args, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    j = json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr)[-1])
    return float(j['input_i']), float(j['input_tp'])


vi, _ = measure(['-i', VOICE])
vg = round(REF_VOICE - vi, 2)
print('声', vi, 'LUFS → 上ヒゲの声にそろえる', vg, 'dB')
assert -6 < vg < 6, vg


def graph(gain):
    return (f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={vg:.2f}dB[voice];[voice]asplit[vo][sc];"
            f"[2:a]aresample=48000,aformat=channel_layouts=stereo,volume={BGM_DB}dB[b0];"
            f"[b0][sc]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350[bd];"
            f"[vo][bd]amix=inputs=2:duration=first:normalize=0,volume={gain:.2f}dB,"
            f"alimiter=limit=0.7079:attack=5:release=50:level=false[a]")


# 1回目＝上げ幅0で混ぜた音を測る（ファイルは作らない）
r = subprocess.run([FF, '-hide_banner', '-nostats', '-i', VIDEO, '-i', VOICE, '-i', BGM, '-filter_complex', graph(0) + ';[a]loudnorm=print_format=json[o]',
                    '-map', '[o]', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace')
j = json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}', r.stderr)[-1])
i0 = float(j['input_i'])
gain = round(TARGET - i0, 2)
print('混ぜたまま', i0, 'LUFS → 上げ幅', gain, 'dB')
assert -6 < gain < 12, gain
tmp = OUT.replace('.mp4', '.tmp.mp4')
if os.path.exists(tmp):
    os.remove(tmp)
r = subprocess.run([FF, '-v', 'error', '-i', VIDEO, '-i', VOICE, '-i', BGM, '-filter_complex', graph(gain), '-map', '0:v', '-map', '[a]',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', tmp],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
assert r.returncode == 0, r.stderr
I, TP = measure(['-i', tmp])
print('仕上がり', I, 'LUFS  最大', TP, 'dBTP')
assert TP <= -1.5, ('山が上限を越えた', TP)
os.replace(tmp, OUT)
print('できた', OUT)
