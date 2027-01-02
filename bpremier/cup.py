"""天皇杯の結果を公式サイトからアプリへ入れる。 python3 -I cup.py 2027-01-05 [--write]   既にある結果は上書きしない
2人が締切前に入れた最大得点者の名前が公式の出場選手に見つからないときは知らせる（表記の違いを人が確かめる）"""
import re,sys,json,html,urllib.request
from datetime import datetime
DB='https://quiz-as-20efb-default-rtdb.asia-southeast1.firebasedatabase.app/results/bpremier'
get=lambda u:urllib.request.urlopen(u,timeout=25).read().decode('utf-8','replace')
norm=lambda s:re.sub(r'[\s・･.]','',re.sub('[－‐−–―]','ー',s))
def parse(s):
    """公式の試合ページ → {h,a,done,T:[[(番号,名前,出場,得点)…]×2]}"""
    w=re.sub(r'<(script|style).*?</\1>','',s,flags=re.S)
    txt=[t.strip() for t in html.unescape(re.sub(r'<[^>]+>','\n',w)).split('\n') if t.strip()]
    T=[];tot=[]
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>',w,re.S):
        c=[html.unescape(re.sub(r'<[^>]+>','¦',x)) for x in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>',r,re.S)]
        if len(c)<15:continue
        v=lambda i:c[i].split('¦·')[0].replace('¦','').strip()
        if v(0)=='No':T.append([])
        elif v(1)=='TOTAL':tot.append(int(v(3)))
        elif T and v(0).isdigit():
            n=re.split(r'¦(?:外|帰)¦|¦*（(?:外国籍選手|帰化選手|スターター|キャプテン)',c[1])[0].replace('¦','').strip()
            p=v(3);T[-1].append((v(0),n,v(2),int(p) if p.isdigit() else None))
    return {'T':T[:2],'tot':tot[:2],'done':'確定' in txt or '試合終了' in txt}
def result(s,names=({},{})):
    g=parse(s)
    if len(g['T'])<2 or len(g['tot'])<2:return None,'まだスタッツがない',g
    if not g['done']:return None,'まだ終わっていない',g
    R=[(i,*p) for i in (0,1) for p in g['T'][i] if p[3] is not None];bad=[i for i in (0,1) if sum(p[4] for p in R if p[0]==i)!=g['tot'][i]]
    if bad or g['tot'][0]==g['tot'][1]:return None,f'!! 得点の合計が合わない {g["tot"]}',g
    top=max(p[4] for p in R);nm=lambda p:names[p[0]].get(norm(p[2])) or p[2]
    return {'h':g['tot'][0],'a':g['tot'][1],'p':top,'s':[nm(p) for p in R if p[4]==top],'z':[nm(p) for p in R if p[4]==0 and re.search('[1-9]',p[3])]},'',g
def main():
    day,write=sys.argv[1],'--write' in sys.argv;src=get('https://lal2323f-crypto.github.io/kyprojects/bpremier/');have=json.loads(get(DB+'.json')) or {}
    roster={norm(n):n for b in re.findall(r"\['#[0-9a-f]{6}','(\d[^']+)'\]",src) for n in [x.split(' ',1)[1] for x in b.split(',')]}
    G=[g for g in re.findall(r"\['(\d{10})','([\d:]+)','([^']+)','([^']+)','[^']+',(\d+)\]",src) if g[0].startswith(day.replace('-',''))]
    if not G:sys.exit('この日の天皇杯の試合がない')
    for gid,t,h,a,m in G:
        rec,why,g=result(get(f'https://zennihon.japanbasketball.jp/2026-27/games/gp-{12864+int(m)}/'),(roster,roster));print(f'M{m} {h} vs {a} [{gid}]',why or f"{rec['h']}-{rec['a']} {rec['s']} {rec['p']}　0点：{'、'.join(rec['z']) or 'なし'}")
        if not rec:continue
        seen={norm(p[1]) for T in g['T'] for p in T};lim=datetime.fromisoformat(f'{day}T{t}:00+09:00').timestamp()*1000
        for w in ('yoshihiro','kyohei'):
            x=have.get(f'p_{gid}_{w}')
            if x and x['ts']<lim:
                n=json.loads(x['v']).get('s') or ''
                if norm(n) not in seen:print(f'   確認：{w} の「{n}」は公式の登録にない。表記の違いか、ロスター外か')
        old=have.get('r_'+gid)
        if old:o=json.loads(old['v']);print('   既に結果あり','一致' if all(o[k]==rec[k] for k in 'hap') and set(o['s'])==set(rec['s']) else '!! 違う '+old['v'],'by',old.get('by'));continue
        if write and len(rec['s'])<=5:
            q=urllib.request.Request(DB+f'/r_{gid}.json',method='PUT',headers={'Content-Type':'application/json'},data=json.dumps({'v':json.dumps(rec,ensure_ascii=False),'by':'auto','ts':{'.sv':'timestamp'}}).encode());urllib.request.urlopen(q,timeout=20).read();print('   アプリに入れた')
if __name__=='__main__':main()
