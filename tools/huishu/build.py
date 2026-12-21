"""Generate CatCard source, the dictionary, and the 16-row lookup table."""
from pathlib import Path
import csv, json, itertools, sys

SRC=Path(__file__).resolve().parent
BASE=SRC.parents[1]
DECK=BASE/'decks'/'huishu'

def rows(name):
    with (SRC/(name+'.tsv')).open(encoding='utf-8') as f:
        return list(csv.DictReader(f,delimiter='\t'))

def words():
    a,b,c,d=rows('words'),rows('turns'),rows('across'),rows('senses')
    assert len(a)==len(b)==len(c)==len(d)==48
    for i,(word,texture,across,sense) in enumerate(zip(a,b,c,d),1):
        assert word['id']==texture['id']==across['id']==sense['id']==f'{i:02d}'
        word.update(texture)
        word.update(across)
        word.update(sense)
        assert len(word['core'])<=8
        assert len(word['other'])==2 and len(word['echo'])==7
        assert None not in word and all(word.values())
        assert len(word['name'])==2 and len(word['verse'])==7
        assert len(word['code'])==4 and set(word['code'])<=set('言事')
        for field,port in zip(('face','reply','send','receive'),word['code']):
            assert (word[field].startswith('“') and word[field].endswith('”'))==(port=='言'),(i,field)
    for k in ('name','verse','heart','hand','core','oracle','ask','voice','sign','test','other','echo','desire','way','risk','hinge','kernel','senses'):
        assert len({q[k] for q in a})==48,k
    assert [q['code'] for q in a]==[''.join(c) for c in itertools.product('言事',repeat=4) for _ in range(3)]
    for field in (('name','other'),('verse','echo')):
        assert len({q[k] for q in a for k in field})==96
    return a

def read_card(q,words):
    other='、'.join(x['name']+'／'+x['other'] for x in words if q['code']==x['code'] and q!=x)
    code=q['code']
    s=f"""{q['kernel']}。
可指　{q['senses']}。

朱席 · {q['name']}　「{q['voice']}」

心愿　{q['heart']}
手法　{q['hand']}
外相　{q['send']}

所获　{q['gain']}。
代价　{q['cost']}。
辨别　{q['test']}。

青席 · {q['other']}　「{q['echo']}」
心愿　{q['desire']}
手法　{q['way']}
外相　{q['reply']}
代价　{q['risk']}。
反问　{q['hinge']}

朱 · 由左往右  {code[0]} → {code[2]}
{q['face']} → {q['send']}
青 · 由右往左  {code[3]} → {code[1]}
{q['receive']} → {q['reply']}

问事　{q['matter']}。
验象　{q['sign']}。
反问　{q['ask']}
祝辞　{q['oracle']}

同形　{other}。接缝不变，心思可以不同。

三张顶齐，朱印朝上。朱席左心、中手、右面，青席从右读回来。圆口为言，菱口为事。只比同色，等高相通。问别人，从面沿本色线倒查，遇断就停。例句只供试读，以本人原话为先。

摆渡　想象朱、青各有一封信，从两端顺线走。中牌上、平、下各差约一成牌高。停稳才过缝，没送完的信随中牌走。若青要答这一次的朱，先等朱到，再等答复。"""
    return s.replace('。。','。')

def deck(words,meta):
    style=dict(nameOn=False,kwOn=False,faceBg='#f9edd3',faceTex=None,imgScale=100,imgX=0,imgY=0,imgFilter='none')
    d=dict(format=1,key='huishu',name='洄书',oldNames=[],order=meta['order'],onTable=True,
        addIfMissing=True,seed=True,symbols='none',useRev=False,
        back=dict(template='huishu',color='#132e3b'),backEdge=False,faceEdge=False,
        note='48 张，96 个席词，16 种四口形各三张。关正逆位。由 tools/huishu 下的四份词表生成。',
        cardStyle=style,cards=[])
    for q in words:
        d['cards'].append(dict(name=q['name'],keyword=q['core'],symbol=None,sym=None,
            faceText=q['verse'],meaning=read_card(q,words),color=4,image=f"assets/deckimg/huishu/{q['id']}.webp",**style))
    return d

def index(words):
    out=['# 洄书 · 十六行字表','','[读法](README.md) · [逐张查字](词典.md)','',
         '牌的朱印统一朝上。每格前为朱席、后为青席。先看左边上下两个口，再看右边上下两个口。圆口是言，菱口是事。比如「言事／事言」一行，左上是圆，左下是菱，右上是菱，右下是圆。猜中牌时，通的一路照抄邻边，断的一路圆菱互换。划掉两端已经使用的牌。','',
         '| 左朱青 | 右朱青 | 甲 | 乙 | 丙 |','|---|---|---|---|---|']
    for code,it in itertools.groupby(words,key=lambda q:q['code']):
        out.append(f"| {code[:2]} | {code[2:]} | "+' | '.join(f"{q['id']} {q['name']}／{q['other']}" for q in it)+' |')
    out.extend(['','## 借耳查表','','行看朱线，由左往右。列看青线，由右往左。两人各选一张，均以朱席词代表自己。取自己的行、对方的列。比如留 19 的朱，借 33 的青，得到 07 至 09。反过来得到 43 至 45。表中编号对应上表。','',
        '| 朱 ↓　青 → | 言→言 | 言→事 | 事→言 | 事→事 |','|---|---|---|---|---|'])
    groups=['言言','言事','事言','事事']
    for red in groups:
        cells=['、'.join(w['id'] for w in words if w['code'][::2]==red and w['code'][3::-2]==blue) for blue in groups]
        out.append('| '+'→'.join(red)+' | '+' | '.join(cells)+' |')
    return '\n'.join(out)+'\n'

def dictionary(words):
    out=['# 洄书 · 四十八象 · 九十六声','','[使用手册](README.md) · [十六行速查](字表.md)','',
         '朱印在上，朱席按左心、中手、右面读。青席按右心、中手、左面读。两边的第一人称各指本席。开头一句是这张牌发生了什么，「可指」列出不同方向。问人时，从两席的心、手、面各选对应位置的一句。只在两行箭头小景里，双引号标言，其余标事。外相看本席箭头的终点。所有引语和动作都是示例，验象只核对事件，心愿要向本人确认。','']
    for q in words:
        s='关键词　'+q['core']+'\n'+read_card(q,words).split('\n\n三张顶齐')[0]
        out.extend([f"## {q['id']} {q['name']} ／ {q['other']} · {q['verse']}",'',f'<img src="faces/{q["id"]}.webp" width="172" alt="{q["name"]}，左{q["code"][:2]}，右{q["code"][2:]}">','',s.replace('\n','<br>\n').replace('<br>\n<br>\n','\n\n'),''])
    return '\n'.join(out)

def generate(check=False):
    a=words()
    meta=json.loads((DECK/'meta.json').read_text(encoding='utf-8'))
    outputs={'deck.json':json.dumps(deck(a,meta),ensure_ascii=False,indent=2)+'\n',
             '字表.md':index(a),'词典.md':dictionary(a)}
    for fn,s in outputs.items():
        path=DECK/fn
        if check:
            if path.read_text(encoding='utf-8')!=s:
                raise SystemExit('需要重新生成 '+str(path))
        else:
            path.write_text(s,encoding='utf-8')
    print('已核对 96 个席词、192 个口、16 组同形字及 '+str(len(outputs))+' 个派生文件。')
if __name__=='__main__':generate('--check' in sys.argv)
