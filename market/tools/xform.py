import sys,re
src,dst=sys.argv[1],sys.argv[2]
s=open(src).read()
def rep(a,b,cnt=1):
    global s
    n=s.count(a)
    assert n==cnt,(n,a[:80])
    s=s.replace(a,b)
rep('<title>台南美食地圖</title>','<title>台南買菜地圖</title>')
rep('<link rel="artifact-thumbnail" href="thumb.jpg">\n','')
rep('/* 台南美食地圖：咖啡、酒館、甜點、小吃四張地圖合成一個 app。每個分頁有自己的配色（晴天、夜晚霓虹、粉嫩午茶、古都紅磚）與店家類型',
    '/* 台南買菜地圖：超市、傳統市場、量販賣場、調味料食材行四張地圖合成一個 app，沿用台南美食地圖的 3D 城市引擎。每個分頁有自己的配色（晨市青綠、古都紅磚、賣場白藍、香料琥珀）')
rep('<button role="tab" data-m="cafe" aria-selected="true">咖啡</button><button role="tab" data-m="bar" aria-selected="false">酒館</button><button role="tab" data-m="dessert" aria-selected="false">甜點</button><button role="tab" data-m="snack" aria-selected="false">小吃</button>',
    '<button role="tab" data-m="super" aria-selected="true">超市</button><button role="tab" data-m="market" aria-selected="false">市場</button><button role="tab" data-m="mart" aria-selected="false">賣場</button><button role="tab" data-m="spice" aria-selected="false">調味</button>')
rep('<h1 id="appTitle">台南咖啡地圖</h1>','<h1 id="appTitle">台南超市地圖</h1>')
rep('<input id="q" type="search" placeholder="搜尋店名、路名"','<input id="q" type="search" placeholder="搜尋店名、路名、品項"')
rep('<button class="chip" data-s="g" aria-pressed="true">Google 評分高到低</button>','<button class="chip" data-s="g" aria-pressed="true">依分類</button>')
rep('店家、照片與評分取自 Google 地圖 4 星以上（2026/12 擷取）','店家位置取自 OpenStreetMap（2026/12 擷取），營業資訊請以店家公告為準')
# tip: no photo placeholder, rating row -> sub category
rep("""    else{const n=document.createElement('div');n.className='tn';n.textContent='沒有照片';tip.append(n)}\n""",'')
rep("""    else{const c=document.createElement('span');c.className='tm';c.textContent='Google 還沒有評分';r.append(c)}""",
    """    else if(p.sub){const c=document.createElement('span');c.className='tm';c.textContent=p.sub;r.append(c)}""")
rep("""    const bits=[];if(p.pr)bits.push(p.pr);if(p.hr)bits.push(/^\\d\\d?:\\d\\d$/.test(p.hr)?p.hr+' 開始營業':p.hr);""",
    """    const bits=[];if(p.hr)bits.push('營業 '+p.hr);""")
# list
rep("""sm.textContent=(p.g?'G '+p.g.toFixed(1):'無評分');""","""sm.textContent=p.sub||'';""")
rep("""const qv=$('q').value.trim().toLowerCase();const L=P.filter(p=>visible(p)&&(!distSel||p.d===distSel)&&(!qv||p.n.toLowerCase().includes(qv)||(p.a&&p.a.toLowerCase().includes(qv))));""",
    """const qv=$('q').value.trim().toLowerCase();const L=P.filter(p=>visible(p)&&(!distSel||p.d===distSel)&&(!qv||p.n.toLowerCase().includes(qv)||(p.a&&p.a.toLowerCase().includes(qv))||(p.i&&p.i.toLowerCase().includes(qv))||(p.sub&&p.sub.includes(qv))));""")
rep("""if(sortBy==='g')L.sort((a,b)=>(gAsc?a.g-b.g:b.g-a.g)||STROKE.compare(a.n,b.n));""",
    """const TO=Object.keys(MODE.types);if(sortBy==='g')L.sort((a,b)=>(gAsc?-1:1)*((TO.indexOf(a.t)-TO.indexOf(b.t))||STROKE.compare(a.sub||'',b.sub||''))||STROKE.compare(a.n,b.n));""")
rep("""q('g').textContent='Google 評分 '+(gAsc?'↑':'↓');""","""q('g').textContent='依分類 '+(gAsc?'↑':'↓');""")
rep("""  else sg.textContent='Google 地圖還沒有評分';""","""  sg.hidden=!p.g;""")
rep("""const sm=document.createElement('small');sm.textContent=p.sub||'';""","""const sm=document.createElement('small');sm.textContent=p.sub||'';sm.style.color=TC[p.t];""")
rep("""<a class="gmap" id="sMap" target="_blank" rel="noopener">在 Google 地圖看照片與評論 ↗</a>""","""<a class="gmap" id="sMap" target="_blank" rel="noopener">在 Google 地圖看照片、評論與營業時間 ↗</a>""")
rep("let SL=['還沒評','不推','普通','還可以','好喝','必去'];","let SL=['還沒評','不推','普通','還可以','好買','必去'];")
# list empty-state text color fine. Modes, themes, subs
i=s.index('const SUBS={s:');j=s.index("let sub='';")
s=s[:i]+"""const SUBS={},OTHER={};
const SUBSM=__SUBSM__;
"""+s[j:]
rep("""   pastel:{""","""   pastel:{""",0) if False else None
i=s.index('const MODES={');j=s.index('function applyTheme')
s=s[:i]+"__MODES__\n"+s[j:]
rep("""THEMES={\n day:""","""THEMES={\n fresh:{night:false,sky:R('#dff1e6'),ground:R('#eef3e8'),park:R('#b9e0a5'),water:R('#8fcbe8'),waterLine:R('#6fb6dc'),road:R('#ffffff'),roadLine:R('#c3cdbc'),no:[150,158,155],
  roof:[[236,232,214],[214,234,206],[246,222,190],[208,226,236],[238,214,206],[230,238,222],[250,238,196],[220,230,214]],st:[[160,206,150],[110,170,200]],
  vars:{sky:'#dff1e6',ink:'#15302a',mist:'#52675f',line:'rgba(20,60,45,.15)',panel:'rgba(255,255,255,.92)',soft:'rgba(20,60,45,.05)',cool:'#0b7a55',card:'#fff',ink2:'#24403a'},scheme:'light'},
 spice:{night:false,sky:R('#f6e7c8'),ground:R('#f4ead6'),park:R('#d3d79f'),water:R('#a6c9d8'),waterLine:R('#86b3c8'),road:R('#fffaf0'),roadLine:R('#d8c39c'),no:[165,152,135],
  roof:[[236,190,120],[222,150,96],[244,214,150],[210,132,90],[232,200,160],[200,160,110],[246,226,180],[216,170,120]],st:[[214,150,90],[170,120,90]],
  vars:{sky:'#f6e7c8',ink:'#33210f',mist:'#7a6248',line:'rgba(90,55,20,.16)',panel:'rgba(255,251,242,.93)',soft:'rgba(90,55,20,.06)',cool:'#9a4a08',card:'#fff',ink2:'#45311d'},scheme:'light'},
 day:""")
# loadMode data
i=s.index("  let raw;try{raw=await getJSON('m/'+m+'/raw.txt')}");j=s.index("const hudEl=$('hud')")
s=s[:i]+"""  let raw;try{raw=await getJSON('m/'+m+'.json')}catch(e){note('店家資料載入失敗，請重新整理');return}
  if(MK!==m)return;
  P=raw.map((a,id)=>{const lat=+a[1],lon=+a[2];const p={id,n:a[0],lat,lon,t:a[3],sub:a[4]||OTHER[a[3]]||'',x:false,g:0,a:a[5]||'',ap:!!a[9],i:a[6]||'',f:Array.isArray(a[7])?a[7]:[],y:[],hr:a[8]||'',k:a[0]+'@'+lat.toFixed(4)+','+lon.toFixed(4)};
    const mm=/^(\\S{1,3}區)/.exec(p.a);p.d=mm?mm[1]:'';return p});
  VALID=new Set(P.map(p=>p.k));INFO=true;KEY='tn-buy-'+m;loadLocal();refreshAll();connectCloud();
}
"""+s[j:]
rep("const m0=MODES[h]?h:'cafe';","const m0=MODES[h]?h:'super';")
rep("if(!MODES[m])m='cafe';","if(!MODES[m])m='super';")
open(dst,'w').write(s)
print('ok',len(s))
