import re
P = [
"My grandmother always told me that {a1}laughter is the best medicine{/}. It makes you feel good when you are healthy, {b1}and{/} helps you feel better when you are sick. Now I am going to explain to you how and why laughter promotes good health.",
"First of all, laughter is good for your body. It increases your blood flow, stimulates your heart beat, and brings more oxygen to your body. Since laughter reduces stress, {a2}it{/} can also help {b2}protect{/} you against heart attacks. Laughter promotes your immune system and your resistance to disease because {b3}it{/} increases the good cells which fight infection.",
"Second, laughter is good for your mind. A good laugh lets you {a3}forget{/} your worries and fears. When you feel more relaxed {a4}and{/} less stressed, your mood improves. Many doctors {a5}and{/} health professionals recommend laughter therapy for {a6}patients{/} with {b4}serious{/} illnesses such as cancer. In some cases, professional clowns help people, especially children, deal with pain or trauma.",
"Finally, laughter is good for your social life because {b5}it creates a positive connection with others{/}. Laughter is contagious. When one person starts laughing, the others usually join in. People who laugh are less likely to argue. Laughter also makes you relaxed {b6}and{/} natural, so it will be easier to make friends.",
"If you want to be healthy, why don't you follow my grandmother's advice? Laughter is really the best medicine!"]
def passage(t):
    def rep(m):
        k,body=m.group(1),m.group(2)
        return f'({k[1]})<u>{body}</u>' if k[0]==t else body
    return '<div class="psg">'+''.join('<p>'+re.sub(r'\{(\w\d)\}(.*?)\{/\}',rep,p)+'</p>' for p in P)+'</div>'
def ch(*xs): return '<div class="ch">'+''.join(f'<div>{"①②③④"[i]} {x}</div>' for i,x in enumerate(xs))+'</div>'
def q(t): return f'<p class="q">{t}</p>'
def table(pts):
    r=''.join(f'<tr><td>{a}</td><td>{b}</td><td>問{i+1}</td><td style="height:{"17mm" if "完答" in b else "7.5mm"}"></td></tr>' for i,(a,b) in enumerate(pts))
    return '<table class="ans"><tr><th style="width:9%">観点</th><th style="width:12%">配点</th><th style="width:10%">問番</th><th>解答欄</th></tr>'+r+'</table>'
QA=[q("問1. 第2パラグラフの主旨として最も適当なものを、次の①〜④から選びなさい。")+ch("Laughter helps us make friends easily.","Laughter has good effects on our body.","Laughter therapy helps patients with cancer.","Laughter lets us forget our worries."),
q("問2. 下線部(1)について、本文で具体的に述べられていることを日本語で説明しなさい。"),
q("問3. 下線部(2)の it は何を指していますか。英語で答えなさい。"),
q("問4. 下線部(3)の forget の意味上の主語として最も適当なものを、次の①〜④から選びなさい。")+ch("a good laugh","you","your worries","fears"),
q("問5. 下線部(4)の and が結びつけているものを、本文中から2か所抜き出しなさい。"),
q("問6. 下線部(5)の and は何と何を結びつけていますか。日本語で答えなさい。"),
q("問7. 下線部(6)の patients とほぼ同じ意味の patient を含む文を、次の①〜④から選びなさい。")+ch("Please be patient. The bus will come soon.","The doctor carefully examined the patient.","She is very patient with small children.","You need to be patient to learn a language."),
q("問8. 次の英文の［　　］に入るものとして最も適当なものを、①〜④から選びなさい。<br>　The main idea of this passage is that ［　　］.")+ch("laughter is good only for people who are sick","laughter has good effects on our body, mind, and social life","doctors should use clowns to treat their patients","we should always listen to our grandparents")]
PA=[("思","2点"),("思","2点"),("知","2点"),("知","3点"),("思","4点 ※完答"),("思","2点"),("知","3点"),("知","2点")]
QB=[q("問1. 第1パラグラフの役割として最も適当なものを、次の①〜④から選びなさい。")+ch("話題を示し、これから説明する内容を予告している。","笑いが体に良いという具体例を挙げている。","筆者の主張に対する反対意見を紹介している。","文章全体をまとめ、読者に行動を呼びかけている。"),
q("問2. 下線部(1)の and が結びつけているものを、本文中から2か所抜き出しなさい。"),
q("問3. 下線部(2)の protect の意味上の主語として最も適当なものを、次の①〜④から選びなさい。")+ch("stress","laughter","you","heart attacks"),
q("問4. 下線部(3)の it は何を指していますか。英語で答えなさい。"),
q("問5. 下線部(4)の serious とほぼ同じ意味の serious を含む文を、次の①〜④から選びなさい。")+ch("He is a serious student and always studies hard.","There was a serious accident on the highway.","Are you serious? I can't believe it!","She looked serious during the meeting."),
q("問6. 下線部(5)について、本文で具体的に述べられていることを日本語で説明しなさい。"),
q("問7. 下線部(6)の and は何と何を結びつけていますか。日本語で答えなさい。"),
q("問8. 次の英文の［　　］に入るものとして最も適当なものを、①〜④から選びなさい。<br>　What the writer wants to tell us most is ［　　］.")+ch("that laughter can cure every disease","that we should laugh more because laughter is good for our health in many ways","that professional clowns are important for children","that the writer's grandmother is a good doctor")]
PB=[("思","2点"),("思","4点 ※完答"),("知","3点"),("知","2点"),("知","3点"),("思","2点"),("思","2点"),("知","2点")]
def test(title,t,Q,pts):
    return f'<div class="pb"><h1>{title}　<small>― 調べ時間：25分、試験時間10分 ―</small></h1><div class="tw"><div class="l">{passage(t)}{"".join(Q[:4])}</div><div class="r">{"".join(Q[4:])}{table(pts)}<p style="margin-top:2mm">知識・理解　　／10　　思考・判断・表現　　／10　　合計　　／20</p></div></div></div>'
memo=open('memo.html',encoding='utf-8').read(); ans=open('ans.html',encoding='utf-8').read()
css=open('style.css',encoding='utf-8').read()
head=lambda extra:f'<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><style>{css}{extra}</style></head><body>'
open('memo_out.html','w',encoding='utf-8').write(head('.memo{column-count:2;column-gap:7mm} .memo h2{margin-top:0} .memo table,.memo ul,.memo .note{break-inside:avoid;margin-bottom:2mm}')+'<div class="memo">'+memo+'</div></body></html>')
mock=test("英コⅢ 小テスト 模擬問題①","a",QA,PA)+test("英コⅢ 小テスト 模擬問題②","b",QB,PB)+ans
open('mock_out.html','w',encoding='utf-8').write(head('')+mock.replace('<div class="pb">','<div class="pb">',)+'</body></html>')
