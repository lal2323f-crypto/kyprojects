import json, html
from real import R
M = json.load(open('match.json'))
DROP = {'7':[2,6],'8':[6],'9':[6],'13':[1,4,5,6,7],'15':[4,6],'21':[3],'22':[2,4,7],'27':[6],'34':[1,2,4,5,7],'36':[3,4],'38':[3,4,6],'59':[6],'44':[1]}
FORCE = {'22':{6:('○','【2】≪24≫')},'34':{3:('○','【2】≪14≫')}}
DOWN = {'45','54','29','33','43','58','46'}
QUIZ = {'20':'○','23':'◎','31':'○','34':'○','61':'○'}
E = html.escape
rows = {}
for (no, sec, what, src, ok, ex, sim) in R:
    k = str(no); r = {int(n): v for n, v in M[k]['res'].items() if v[1] != '文中'}
    for n in DROP.get(k, []): r.pop(n, None)
    r.update(FORCE.get(k, {}))
    if k in DOWN: r = {n: ('○', v[1]) for n, v in r.items()}
    q = QUIZ.get(k, '')
    best = '◎' if any(v[0] == '◎' for v in r.values()) or q == '◎' else ('○' if r or q else '―')
    rows[k] = (no, sec, what, src, ok, r, q, best)
n_all = len(rows); ex = sum(1 for v in rows.values() if v[7] == '◎'); si = sum(1 for v in rows.values() if v[7] == '○'); no_ = n_all - ex - si
wrong = [v for v in rows.values() if not v[4]]
wrong_in = sum(1 for v in wrong if v[7] != '―')
per = {n: sum(1 for v in rows.values() if n in v[5]) for n in range(1, 8)}
per_ex = {n: sum(1 for v in rows.values() if n in v[5] and v[5][n][0] == '◎') for n in range(1, 8)}
TITLES = {1: '北欧地域の地形・地理（地図）', 2: '北欧の気候や習慣', 3: '北欧の産業や社会制度', 4: 'アフリカの地形や気候', 5: 'アフリカの習慣や歴史'}
body = []
for sec in range(1, 6):
    trs = []
    for v in rows.values():
        if v[1] != sec: continue
        no, _, what, src, ok, r, q, best = v
        cls = {'◎': 'ex', '○': 'si', '―': 'no'}[best]
        lab = {'◎': '完全一致', '○': '類似', '―': 'なし'}[best]
        cells = ''.join(f'<td class="m">{r[n][0]} <span class="loc">{E(r[n][1])}</span></td>' if n in r else '<td class="m dash">―</td>' for n in range(1, 8))
        trs.append(f'<tr class="{cls}"><td class="no">≪{no}≫</td><td>{E(what)}</td><td class="src">{E(src)}</td><td class="j">{lab}</td>{cells}<td class="m">{q or "―"}</td></tr>')
    body.append(f'<h2>大設問{sec}　{TITLES[sec]}</h2><table><thead><tr><th>本番</th><th>問題の中身（正解）</th><th>出どころ</th><th>判定</th>' + ''.join(f'<th>模擬{"①②③④⑤⑥⑦"[n-1]}</th>' for n in range(1, 8)) + '<th>小テスト</th></tr></thead><tbody>' + ''.join(trs) + '</tbody></table>')
wl = ''.join(f'<tr><td class="no">≪{v[0]}≫</td><td>{E(v[2])}</td><td>{ {"◎":"模擬で完全一致の練習あり","○":"模擬で類似の練習あり","―":"模擬になし"}[v[7]] }</td><td>{E("・".join("模擬"+"①②③④⑤⑥⑦"[n-1] for n in sorted(v[5])) or "―")}</td></tr>' for v in wrong)
summ = f'''<div class="cards"><div class="card"><div class="cn">{n_all}問</div>本番の問題数<br>（マーク65＋記述9）</div><div class="card ex"><div class="cn">{ex}問</div>どれかの模擬・小テストと完全一致</div><div class="card si"><div class="cn">{si}問</div>類似だけ</div><div class="card no"><div class="cn">{no_}問</div>模擬になかった問題</div></div>
<p class="note">◎ 完全一致：同じことを聞き、答えも同じ（聞き方の向きや選択肢の形の小さなちがいはふくむ）。○ 類似：同じ知識を、別の形（穴埋め⇔選択、逆向きの聞き方、関連する語）で聞いている。― その模擬にはない。マスの小さい字はその模擬の場所（例：【2】≪9≫＝大設問2の≪9≫）。本番の正解は正答表が無いので私の判断。</p>
<h2>模擬ごとの当たり方</h2><table class="sm"><tr><th></th>''' + ''.join(f'<th>模擬{"①②③④⑤⑥⑦"[n-1]}</th>' for n in range(1, 8)) + '</tr><tr><th>本番と重なった問題（◎＋○）</th>' + ''.join(f'<td>{per[n]}</td>' for n in range(1, 8)) + '</tr><tr><th>そのうち完全一致</th>' + ''.join(f'<td>{per_ex[n]}</td>' for n in range(1, 8)) + '</tr></table>'
miss = ''.join(f'<li>≪{v[0]}≫ {E(v[2])}（出どころ：{E(v[3])}）</li>' for v in rows.values() if v[7] == '―')
tail = f'''<h2>模擬になかった問題</h2><ul>{miss}</ul>'''
two={2,4,24,25,26,27,28,29,31,32,34,35,51,54,56,58,59}
def pt(no): return 2 if isinstance(no,str) or no in two else 1
pex=sum(pt(v[0]) for v in rows.values() if v[7]=='◎'); psi=sum(pt(v[0]) for v in rows.values() if v[7]=='○'); pno=sum(pt(v[0]) for v in rows.values() if v[7]=='―')
lo=round(pex+psi*0.6+pno*0.25); hi=round(pex+psi*0.8+pno*0.25)
SCORE = f'''<h2>模擬①〜⑦と小テストをしっかり覚えた場合の予想得点</h2>
<p class="note">配点は正答表・配点表が無いため仮に設定（記述各2点、文中の空欄各1点、図・表・文を選ぶ問題17問を各2点、そのほかの選択問題各1点で合計100点）。</p>
<table class="sm2"><tr><th>区分</th><th>問題数</th><th>配点</th><th>しっかり覚えた人の取れ方（見込み）</th></tr>
<tr><td>模擬・小テストと完全一致</td><td>{ex}問</td><td>{pex}点</td><td>ほぼすべて取れる → {pex}点</td></tr>
<tr><td>類似（聞き方の向きや形がちがう）</td><td>{si}問</td><td>{psi}点</td><td>意味まで理解していれば6〜8割 → {round(psi*0.6)}〜{round(psi*0.8)}点</td></tr>
<tr><td>模擬になかった</td><td>{no_}問</td><td>{pno}点</td><td>4択の勘（4分の1）</td></tr>
<tr><td><b>合計</b></td><td>{n_all}問</td><td>100点</td><td><b>約{lo}〜{hi}点（目安は90点前後）</b></td></tr></table>
<p class="note">類似の問題で差がつきやすい例：≪32≫ 模擬は「フィンランドで採れる資源＝クロム」、本番は「クロムを産出する国＝フィンランド」。≪45≫ 模擬は「焼畑で栽培するイモ＝キャッサバ」、本番は「栽培できる作物＝イモ類」。≪54≫ 模擬は「雨季と乾季」「サバンナ」の語、本番は特徴を述べた文を選ぶ形。答えの語だけでなく意味まで覚えると、類似の問題も取りやすい。</p>'''
CSS = '''@page{size:A4 landscape;margin:9mm}body{font-family:"IPAGothic",sans-serif;font-size:8.6pt;color:#111}h1{font-size:15pt;margin:0}.sub{font-size:9pt;margin:1mm 0 3mm}
h2{font-size:11pt;background:#333;color:#fff;padding:1mm 3mm;margin:4mm 0 1.5mm;page-break-after:avoid}
table{border-collapse:collapse;width:100%}td,th{border:1px solid #999;padding:0.8mm 1.2mm;vertical-align:middle}th{background:#ddd;font-size:8pt}
tr{page-break-inside:avoid}.no{white-space:nowrap;font-weight:bold;text-align:center}.src{font-size:7.3pt;color:#333;width:16%}
.j{white-space:nowrap;text-align:center;font-weight:bold;width:5%}.m{text-align:center;width:5.6%;font-size:9pt;line-height:1.1}.loc{font-size:6.3pt;color:#333;white-space:nowrap}.dash{color:#aaa}
tr.ex td{background:#eef6ee}tr.si td{background:#fffbe8}tr.no td{background:#fbeaea}
.cards{display:flex;gap:4mm;margin:2mm 0}.card{flex:1;border:1.5px solid #555;padding:2mm;text-align:center;font-size:9pt}.cn{font-size:20pt;font-weight:bold}.card.ex{background:#eef6ee}.card.si{background:#fffbe8}.card.no{background:#fbeaea}
.note{font-size:8pt;margin:1mm 0}.sm td,.sm th{text-align:center;font-size:9pt}.sm2 td{font-size:8.5pt}ul{margin:1mm 0 0 6mm;padding:0}li{margin:0.8mm 0}'''
from soukatsu import S as SOUKATSU
h = f'<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><style>{CSS}</style></head><body><h1>2学期期末テスト（本番）と模擬①〜⑦・小テストの対応表</h1><div class="sub">地理総合　2026年12月1日実施の本番テスト全{n_all}問を、模擬問題①〜⑦とスライド確認テストのすべてと1問ずつ照らし合わせた結果（本番の正解は正答表が無いので私の判断）</div>{summ}{"".join(body)}{SCORE}{tail}{SOUKATSU}</body></html>'
open('taiou.html', 'w').write(h)
print(n_all, ex, si, no_, len(wrong), wrong_in, per, per_ex)
print([v[0] for v in rows.values() if v[7]=='―'])
print([(v[0], v[7]) for v in wrong])
