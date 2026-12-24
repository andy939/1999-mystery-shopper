import json,glob,re,sys,os,difflib,unicodedata
sys.stdout.reconfigure(encoding='utf-8')
W=os.path.dirname(os.path.abspath(__file__)); B=sys.argv[1]
def N(t): return ''.join(c for c in unicodedata.normalize('NFKC',str(t)) if unicodedata.category(c)[0] in 'LN' or c in '%<>$+')
I={x['n']:x for x in json.load(open(f'{W}/in_{B}.json',encoding='utf-8'))}
TY={'L1':[{'口語情境'}],'L2':[{'口語情境'},{'用詞落差'}],'L3':[{'條件判斷'},{'條件判斷','時效'}],'L4':[{'錯誤前提'},{'多意圖'}]}
out=[];err=[];seen=set();qs=set()
for f in sorted(glob.glob(f'{W}/raw_{B}_*.json')):
    for r in json.load(open(f,encoding='utf-8')):
        n,lv=r.get('n'),r.get('lv'); tag=f'n={n} {lv}'; e=[]
        x=I.get(n)
        if not x: err.append(tag+' 無此序號'); continue
        if lv not in x['need']: e.append('不在 need')
        if (n,lv) in seen: e.append('同難度重複')
        seen.add((n,lv))
        if set(r['type']) not in TY.get(lv,[]): e.append('type 不合')
        fp='錯誤前提' in r['type']
        if r['expect']!=('糾正' if fp else '回答'): e.append('expect 不合')
        if fp and not r['avoid']: e.append('錯誤前提缺 avoid')
        q=r['q']; 
        if not 10<=len(q)<=(95 if lv=='L4' else 75): e.append(f'題長 {len(q)}')
        if N(q) in qs: e.append('批內重複')
        qs.add(N(q))
        for h in x['has']+[x['q']]:
            if difflib.SequenceMatcher(None,N(q),N(h)).ratio()>.88: e.append('太像既有題或標題：'+h[:25])
        A=N(x['a'])
        if not 1<=len(r['points'])<=4: e.append('要點數')
        for p in ([] if x['blank'] else r['points']):
            if N(p) not in A: e.append('要點非原文：'+p)
            if not 2<=len(p)<=34: e.append(f'要點長 {len(p)}：'+p)
        if x['blank']: r['points']=['站上無內文，應引導查看附件或官網','或轉介'+x['unit']]; r['note']='答覆空白或僅連結：'+(r.get('note') or '')
        if not r.get('note'): e.append('缺 note')
        if e: err.append(tag+' '+'；'.join(e)); continue
        out.append(dict(id=f"XB{B}-{n:03d}{'abcd'[int(lv[1])-1]}",src='AI',q=q,lv=lv,type=r['type'],faqs=[x['sid']],expect=r['expect'],points=r['points'],avoid=r['avoid'],note=r['note']))
out.sort(key=lambda q:q['id'])
json.dump(out,open(f'{W}/out_{B}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
miss=[f'{n}{l}' for n,x in I.items() for l in x['need'] if (n,l) not in seen]
import collections as C
print('通過',len(out),dict(C.Counter(q['lv'] for q in out)),dict(C.Counter(q['type'][0] for q in out if q['lv']=='L4')),'錯誤',len(err)); print('\n'.join(err)); print('未出',len(miss),miss)
