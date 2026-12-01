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
        trs.append(f'<tr class="{cls}"><td class="no">≪{no}≫</td><td>{E(what)}</td><td class="src">{E(src)}</td><td class="you">{"○" if ok else "×"}</td><td class="j">{lab}</td>{cells}<td class="m">{q or "―"}</td></tr>')
    body.append(f'<h2>大設問{sec}　{TITLES[sec]}</h2><table><thead><tr><th>本番</th><th>問題の中身（正解）</th><th>出どころ</th><th>あなた</th><th>判定</th>' + ''.join(f'<th>模擬{"①②③④⑤⑥⑦"[n-1]}</th>' for n in range(1, 8)) + '<th>小テスト</th></tr></thead><tbody>' + ''.join(trs) + '</tbody></table>')
wl = ''.join(f'<tr><td class="no">≪{v[0]}≫</td><td>{E(v[2])}</td><td>{ {"◎":"模擬で完全一致の練習あり","○":"模擬で類似の練習あり","―":"模擬になし"}[v[7]] }</td><td>{E("・".join("模擬"+"①②③④⑤⑥⑦"[n-1] for n in sorted(v[5])) or "―")}</td></tr>' for v in wrong)
summ = f'''<div class="cards"><div class="card"><div class="cn">{n_all}問</div>本番の問題数<br>（マーク65＋記述9）</div><div class="card ex"><div class="cn">{ex}問</div>どれかの模擬・小テストと完全一致</div><div class="card si"><div class="cn">{si}問</div>類似だけ</div><div class="card no"><div class="cn">{no_}問</div>模擬になかった問題</div></div>
<p class="note">◎ 完全一致：同じことを聞き、答えも同じ（聞き方の向きや選択肢の形の小さなちがいはふくむ）。○ 類似：同じ知識を、別の形（穴埋め⇔選択、逆向きの聞き方、関連する語）で聞いている。― その模擬にはない。マスの小さい字はその模擬の場所（例：【2】≪9≫＝大設問2の≪9≫）。「あなた」は問題用紙の書き込みからの判定（正答表が無いので私の判断）。</p>
<h2>模擬ごとの当たり方</h2><table class="sm"><tr><th></th>''' + ''.join(f'<th>模擬{"①②③④⑤⑥⑦"[n-1]}</th>' for n in range(1, 8)) + '</tr><tr><th>本番と重なった問題（◎＋○）</th>' + ''.join(f'<td>{per[n]}</td>' for n in range(1, 8)) + '</tr><tr><th>そのうち完全一致</th>' + ''.join(f'<td>{per_ex[n]}</td>' for n in range(1, 8)) + '</tr></table>'
miss = ''.join(f'<li>≪{v[0]}≫ {E(v[2])}（出どころ：{E(v[3])}）</li>' for v in rows.values() if v[7] == '―')
tail = f'''<h2>間違えた問題と模擬の関係（{len(wrong)}問）</h2><table class="sm2"><tr><th>本番</th><th>問題</th><th>模擬での扱い</th><th>入っていた模擬</th></tr>{wl}</table>
<p class="note">間違えた{len(wrong)}問のうち<b>{wrong_in}問は模擬に入っていた</b>。</p>
<h2>模擬になかった問題</h2><ul>{miss}</ul>'''
CSS = '''@page{size:A4 landscape;margin:9mm}body{font-family:"IPAGothic",sans-serif;font-size:8.6pt;color:#111}h1{font-size:15pt;margin:0}.sub{font-size:9pt;margin:1mm 0 3mm}
h2{font-size:11pt;background:#333;color:#fff;padding:1mm 3mm;margin:4mm 0 1.5mm;page-break-after:avoid}
table{border-collapse:collapse;width:100%}td,th{border:1px solid #999;padding:0.8mm 1.2mm;vertical-align:middle}th{background:#ddd;font-size:8pt}
tr{page-break-inside:avoid}.no{white-space:nowrap;font-weight:bold;text-align:center}.src{font-size:7.3pt;color:#333;width:16%}.you{text-align:center;font-weight:bold;width:3%}
.j{white-space:nowrap;text-align:center;font-weight:bold;width:5%}.m{text-align:center;width:5.6%;font-size:9pt;line-height:1.1}.loc{font-size:6.3pt;color:#333;white-space:nowrap}.dash{color:#aaa}
tr.ex td{background:#eef6ee}tr.si td{background:#fffbe8}tr.no td{background:#fbeaea}
.cards{display:flex;gap:4mm;margin:2mm 0}.card{flex:1;border:1.5px solid #555;padding:2mm;text-align:center;font-size:9pt}.cn{font-size:20pt;font-weight:bold}.card.ex{background:#eef6ee}.card.si{background:#fffbe8}.card.no{background:#fbeaea}
.note{font-size:8pt;margin:1mm 0}.sm td,.sm th{text-align:center;font-size:9pt}.sm2 td{font-size:8.5pt}ul{margin:1mm 0 0 6mm;padding:0}li{margin:0.8mm 0}'''
h = f'<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><style>{CSS}</style></head><body><h1>2学期期末テスト（本番）と模擬①〜⑦・小テストの対応表</h1><div class="sub">地理総合　2026年12月1日実施の本番テスト全{n_all}問を、模擬問題①〜⑦とスライド確認テストのすべてと1問ずつ照らし合わせた結果（本番の正解は正答表が無いので私の判断）</div>{summ}{"".join(body)}{tail}</body></html>'
open('taiou.html', 'w').write(h)
print(n_all, ex, si, no_, len(wrong), wrong_in, per, per_ex)
print([v[0] for v in rows.values() if v[7]=='―'])
print([(v[0], v[7]) for v in wrong])
