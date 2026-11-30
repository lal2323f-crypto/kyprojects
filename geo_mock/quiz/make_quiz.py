import html, re
E = html.escape
# (問題, 選択肢 or None, 正解, 出どころ, ★出そう)
Q = [
# 北欧
('デンマークが位置する半島は平坦で、最も高い地点でも約何mか。', ['72', '172', '572', '1172'], '172', 'スライド北欧p.8', False),
('フィンランドの人々が、サウナの後によくすることを選びなさい。', ['湖に飛び込む', '温泉に入る', '雪の上で昼寝をする', '海で泳ぐ'], '湖に飛び込む', 'スライド北欧p.11', False),
('白夜の季節のスウェーデン北部では、空がほんのり明るいまま、夜中の何時を迎えるか。', ['18時', '21時', '0時', '3時'], '0時', 'スライド北欧p.23', False),
('真冬のスウェーデンでは、1日のうち約何時間が真っ暗になるか。', ['6時間', '12時間', '18時間', '24時間'], '18時間', 'スライド北欧p.24', False),
('サーミの手工芸品で、お土産としても人気のある木製のカップを何と呼ぶか。', None, 'ククサ', 'スライド北欧p.25', False),
('スウェーデンの休憩時間「フィーカ」は、1回あたり何分程度か。', ['5分', '15分', '45分', '90分'], '15分', 'スライド北欧p.26', False),
('デンマークで、長く暗い冬を家の中で居心地よく過ごすために癒しとして使われるものとして、スライドで紹介されたものを選びなさい。', ['ロウソク', '暖炉の薪', '観葉植物', '電気毛布'], 'ロウソク', 'スライド北欧p.27', False),
('カルダモン入りの、北欧のスパイス入りのお菓子を選びなさい。', ['セムラ', 'マカロン', 'ティラミス', 'チュロス'], 'セムラ', 'スライド北欧p.29', False),
('ジンジャークッキー入りの、北欧のお菓子を選びなさい。', ['ルーネベリタルト', 'バウムクーヘン', 'パンナコッタ', 'エッグタルト'], 'ルーネベリタルト', 'スライド北欧p.29', False),
('サウナは、2000年以上前からあったとされるが、さらに何年以上前からという説もあるか。', ['3000年', '6000年', '1万年', '3万年'], '6000年', 'スライド北欧p.31', False),
('もともとは極夜の終わり（冬至）を祝い、神に肉を捧げた祝祭が起源の北欧の行事を何と呼ぶか。', None, 'ユール', 'スライド北欧p.34', True),
('北欧で「クリスマス」といえば食べられる肉料理を選びなさい。', ['七面鳥', '豚肉（ハム）', '牛肉のステーキ', '鴨肉'], '豚肉（ハム）', 'スライド北欧p.34', True),
('4月30日か5月1日に行われる、春の到来を祝って焚き火を行う北欧の祭典を何と呼ぶか。', None, 'ヴァルプルギス', 'スライド北欧p.34', True),
('スウェーデンのキルナ鉱山には、約何トンの資源があると推測されているか。', ['約5100万トン', '約5億トン', '約51億トン', '約510億トン'], '約51億トン', 'スライド北欧p.35', False),
('キルナ鉱山の鉄鉱石を輸出するスウェーデンの港で、冬は凍ってしまう港を何と呼ぶか。', None, 'ルレオ', 'スライド北欧p.35', True),
('冬にキルナ鉱山の鉄鉱石を運んで輸出する、ノルウェーの不凍港を何と呼ぶか。', None, 'ナルヴィク', 'スライド北欧p.35', True),
('スウェーデンの国土に占める森林の割合を選びなさい。', ['39%', '49%', '69%', '89%'], '69%', 'スライド北欧p.38', False),
('スウェーデンは、製材の何%を輸出しているか。', ['25%', '45%', '65%', '85%'], '85%', 'スライド北欧p.38', False),
('北欧5か国の、所得に対する税の負担率は約何%か（日本は48%）。', ['25%', '35%', '55%', '75%'], '55%', 'スライド北欧p.41', False),
('北欧で医療費が無償となるのは、何才未満と何才以上の人か。', ['6才未満と70才以上', '12才未満と75才以上', '18才未満と85才以上', '20才未満と90才以上'], '18才未満と85才以上', 'スライド北欧p.41', False),
('スライドで紹介された、日本の幸福度の順位を選びなさい。', ['11位', '31位', '61位', '91位'], '61位', 'スライド北欧p.42', False),
('ジェンダーギャップ指数で、10年以上連続で1位の国を選びなさい。', ['アイスランド', 'ノルウェー', 'スウェーデン', 'デンマーク'], 'アイスランド', 'スライド北欧p.43', False),
('2024年にNATOに加盟したスウェーデンは、約何年間の軍事的中立をやめたか。', ['約50年', '約75年', '約100年', '約200年'], '約200年', 'スライド北欧p.45', False),
# アフリカ
('アフリカの地域区分で、国の数が最も多い地域を選びなさい。', ['南部アフリカ', '西アフリカ', '中部アフリカ', '東アフリカ'], '西アフリカ', 'スライドアフリカp.3（北6・西15・中部9・南部10・東14）', False),
('アフリカの地域区分で、国の数が6か国と最も少ない地域を選びなさい。', ['北アフリカ', '中部アフリカ', '南部アフリカ', '東アフリカ'], '北アフリカ', 'スライドアフリカp.3', False),
('新期造山帯のアトラス山脈周辺の原油は、世界の約何%を占めるか。', ['約3%', '約8%', '約20%', '約40%'], '約8%', 'スライドアフリカp.10', False),
('サハラ以北で多数を占めるイスラームの宗派を何と呼ぶか。', None, 'スンナ派', 'スライドアフリカp.25', True),
('アフリカの土着宗教のうち、スライドで神を表す図形が紹介された宗教を何と呼ぶか。', None, 'ヴードゥー教', 'スライドアフリカp.26', True),
('アフリカの北端・南端の地中海式農業で、冬に栽培される作物を選びなさい。', ['小麦・大麦', 'カカオ・コーヒー', 'キャッサバ・タロイモ', '茶・綿花'], '小麦・大麦', 'スライドアフリカp.31', False),
('アフリカの北端・南端の地中海式農業で、乾燥に強い家畜として飼育されているものを選びなさい。', ['ヒツジ・ヤギ', 'ウシ・ブタ', 'ラクダ・ウマ', 'トナカイ・ヤク'], 'ヒツジ・ヤギ', 'スライドアフリカp.31', False),
('モロッコにある世界最大級の太陽光発電所を何と呼ぶか。', None, 'ワルザザード太陽光発電所', 'スライドアフリカp.36', True),
('「債務の罠」は、カタカナを使って「債務の〔　〕」ともよばれる。〔　〕にあてはまる語を答えなさい。', None, 'トラップ', 'スライドアフリカp.42', False),
('蚊やマダニによって感染する熱帯風土病として、マラリアとともにスライドで紹介されたものを選びなさい。', ['デング熱', 'コレラ', '結核', '狂犬病'], 'デング熱', 'スライドアフリカp.46', False),
]
CIR = '①②③④'
# ヒント漏れチェック
probs = []
for i, (q, ch, a, s, st) in enumerate(Q):
    key = re.sub(r'（.*?）', '', a)
    for j, (q2, ch2, a2, s2, st2) in enumerate(Q):
        if i == j: continue
        txt = q2 + ' '.join(ch2 or [])
        if len(key) >= 2 and key in txt: probs.append(f'{i+1}「{key}」→{j+1}')
print('LEAK', probs)
# 正解位置：順に散らす
import random
rnd = random.Random(7); seq = []
body = []; key = []
k = 0
for i, (q, ch, a, s, st) in enumerate(Q, 1):
    mark = '★' if st else ''
    if ch:
        pos = [0, 1, 2, 3][k % 4]; k += 1
        others = [c for c in ch if c != a]
        if all(re.match(r'^[約]?[\d.,]+', c) for c in ch): opts = ch
        else: opts = others[:pos] + [a] + others[pos:]
        p = opts.index(a)
        body.append(f'<div class="q"><div class="qrow"><div class="qb"><span class="n">{i}.</span>{mark}{E(q)}<div class="ch">' + ''.join(f'<span>{CIR[m]}{E(c)}</span>' for m, c in enumerate(opts)) + f'</div></div><div class="box"></div></div></div>')
        key.append((i, st, f'{CIR[p]} {a}', s))
    else:
        body.append(f'<div class="q"><div class="qrow"><div class="qb"><span class="n">{i}.</span>{mark}{E(q)}</div><div class="box wide"></div></div></div>')
        key.append((i, st, a, s))
CSS = '''@page{size:A4;margin:13mm 14mm}body{font-family:"IPAGothic",sans-serif;font-size:10.2pt;line-height:1.6;color:#111}
h1{font-size:15pt;margin:0 0 1mm}.sub{font-size:9pt;margin-bottom:3mm}h2{font-size:11.5pt;border-bottom:1.5px solid #000;margin:4mm 0 2mm}
.q{margin:1.8mm 0;page-break-inside:avoid;border-bottom:1px dotted #bbb;padding-bottom:1.2mm}.qrow{display:flex;align-items:flex-end}.qb{flex:1}
.n{font-weight:bold;display:inline-block;width:8mm}.ch{margin:0.8mm 0 0 8mm;display:flex}.ch span{flex:1;padding-right:2mm}
.box{width:12mm;height:8mm;border:1.2px solid #000;margin-left:3mm;flex:none}.box.wide{width:52mm}
.key{page-break-before:always}.kc{display:flex;gap:5mm;align-items:flex-start}.kcol{flex:1}.kt{font-weight:bold;font-size:11pt;margin-bottom:1mm}
table{border-collapse:collapse;width:100%}td{border:1px solid #888;padding:1.4mm 2mm;vertical-align:middle}
.kn{width:7mm;text-align:center;font-weight:bold;font-size:11pt}.ka{font-size:12.5pt;font-weight:bold}.ks{font-size:7.5pt;color:#555;width:21mm}
tr.st td{background:#eee}'''
n_hoku = 23
def krow(i, st, a, s):
    src = s.replace('スライド', '').replace('（北6・西15・中部9・南部10・東14）', '')
    return f'<tr class="{"st" if st else ""}"><td class="kn">{i}</td><td class="ka">{"★" if st else ""}{E(a)}</td><td class="ks">{E(src)}</td></tr>'
def ktab(rows, title): return f'<div class="kcol"><div class="kt">{title}</div><table>' + ''.join(krow(*r) for r in rows) + '</table></div>'
KEYHTML = ktab(key[:n_hoku], '北欧') + ktab(key[n_hoku:], 'アフリカ')
h = f'''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<h1>地理総合　スライドの細かい語　確認テスト</h1><div class="sub">全{len(Q)}問　模擬問題①〜⑥で出していない、スライドの語・数字・例。★は本番で出る可能性が高いもの。　　組　　番　氏名＿＿＿＿＿＿＿＿＿＿</div>
<h2>北欧（スライド「地誌04 北欧」）</h2>{"".join(body[:n_hoku])}
<h2>アフリカ（スライド「地誌05 アフリカ」）</h2>{"".join(body[n_hoku:])}
<div class="key"><h2>解答（★は本番で出る可能性が高いもの）</h2><div class="kc">{KEYHTML}</div></div></body></html>'''
open('quiz.html', 'w').write(h)
