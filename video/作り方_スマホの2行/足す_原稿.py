# 今の原稿に「スマホのアプリでは、」「「＋」の中の「プラグイン」から選びます。｜プラスの中の、プラグインから選びます。」の2行を足した新しい原稿を作る（2026-12-02）
#   使い方：py 足す_原稿.py <作業フォルダ> <今の原稿.txt> <新しい原稿.txt> <名前（【】の中）> <声の名前> <今の声のフォルダ>
#   足す所＝「何も打たずに、送信の矢印を押すだけ。」の行のすぐ後（1つだけあるのを確かめる）。足した2行の最初の字幕の番号（0から）を出す
import os, re, sys
d, src, dst, name, voice, avoice = sys.argv[1:7]
os.chdir(d)
assert not os.path.exists(dst), 'もうある＝上書きしない: ' + dst
L = open(src, encoding='utf-8').read().split('\n')
i = [k for k, l in enumerate(L) if l.strip() == '何も打たずに、送信の矢印を押すだけ。']
assert len(i) == 1, i
L.insert(i[0] + 1, 'スマホのアプリでは、')
L.insert(i[0] + 2, '「＋」の中の「プラグイン」から選びます。｜プラスの中の、プラグインから選びます。')
v = re.search(r'_案(\d+)', dst).group(1)
head = (f'# フヤセルAI【{name}】でできること（説明動画）原稿の案{v}（2026-12-02）\n'
        f'# {src} から足した所＝使い方にスマホのアプリでの呼び出し方の2行（上ヒゲ銘柄 案3と同じ文・本人の決め＝もう出している説明動画にも足す）\n'
        f'#   足した2行の声＝作業_プラグイン動画_スマホの2行_20261202\\{voice}_1 の写し（本人の耳でOK）。ほかは今の声（{avoice} ほか）のまま\n'
        '#   iPhone の画面は未確認（Android と同じと見て「スマホのアプリでは」と言う）\n'
        f'# 以下は {src} の頭書き')
L.insert(0, head)
with open(dst + '.tmp', 'w', encoding='utf-8', newline='\n') as f:
    f.write('\n'.join(L))
os.replace(dst + '.tmp', dst)
want = []
for raw in L:
    s = raw.strip()
    if s and not s.startswith('#'):
        want.append(s)
print('足した2行の最初の字幕の番号', want.index('スマホのアプリでは、'))
