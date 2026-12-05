import json,collections
TY={'super':{'p':['全聯',[0,92,230],'#0050c8'],'c':['連鎖・在地超市',[255,96,0],'#c84a00'],'o':['有機・天然',[20,170,60],'#0e7a34']},
 'market':{'m':['傳統市場',[230,30,40],'#b8141c'],'h':['黃昏・早市',[255,150,0],'#b36200'],'w':['批發市場',[120,60,200],'#5a2ea0'],'f':['生鮮專賣',[0,150,200],'#00739a']},
 'mart':{'a':['美式賣場',[200,16,46],'#b0102a'],'e':['歐式量販',[0,84,166],'#004a94'],'l':['本土量販・百貨',[255,170,0],'#a06800']},
 'spice':{'s':['南北貨・調味料行',[190,70,0],'#9a3a00'],'m':['市場乾貨攤',[220,30,60],'#b0142e'],'i':['進口調味',[0,110,200],'#005ca8'],'n':['天然有機調味',[40,160,60],'#1c7a34'],'b':['烘焙材料',[230,0,140],'#b0006c']}}
META={'super':('台南超市地圖','fresh','超市'),'market':('台南傳統市場地圖','warm','傳統市場、黃昏市場、批發市場與生鮮專賣'),'mart':('台南量販賣場地圖','day','美式、歐式與本土量販賣場'),'spice':('台南調味料地圖','spice','南北貨、調味料、進口與天然調味、烘焙材料')}
subsm={};modes={}
for m,T in TY.items():
    L=json.load(open(f'out/{m}.json'))
    c=collections.Counter((x[3],x[4]) for x in L)
    subs={t:[[s] for (tt,s),_ in sorted(c.items(),key=lambda kv:-kv[1]) if tt==t] for t in T}
    subsm[m]=[subs,{t:'' for t in T}]
    title,theme,desc=META[m]
    modes[m]={'title':title,'theme':theme,'good':'好買','subs':True,'types':T,'credit':f'{desc} {len(L)} 處'}
src=open('test.html').read()
src=src.replace('__SUBSM__',json.dumps(subsm,ensure_ascii=False)).replace('__MODES__','const MODES='+json.dumps(modes,ensure_ascii=False)+';')
open('index.html','w').write(src)
print('ok')
