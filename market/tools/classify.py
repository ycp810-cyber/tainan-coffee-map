import json, sys, re, math, collections
src, outdir = sys.argv[1], sys.argv[2]
D = json.load(open(src))

def nm(t):
    n = t.get('name:zh-Hant') or t.get('name:zh') or t.get('name') or ''
    return re.sub(r'i郵箱$','',n.strip()).strip()

def has(s, pat): return re.search(pat, s, re.I) is not None

DAYS = {'Mo': '一', 'Tu': '二', 'We': '三', 'Th': '四', 'Fr': '五', 'Sa': '六', 'Su': '日', 'PH': '國定假日'}
def hours(h):
    if not h: return ''
    h = h.strip()
    if h == '24/7': return '24 小時'
    s = re.sub(r'\bMo-Su\b', '每天', h)
    s = re.sub(r'\b(Mo|Tu|We|Th|Fr|Sa|Su)-(Mo|Tu|We|Th|Fr|Sa|Su)\b', lambda m: '週' + DAYS[m[1]] + '至週' + DAYS[m[2]], s)
    s = re.sub(r'\b(Mo|Tu|We|Th|Fr|Sa|Su|PH)\b', lambda m: ('週' if m[1] != 'PH' else '') + DAYS[m[1]], s)
    s = s.replace(' off', ' 休息').replace('off', '休息').replace(';', '；').replace(',', '、')
    return s

def addr(t, d):
    st = t.get('addr:street') or t.get('addr:place') or ''
    hn = t.get('addr:housenumber') or ''
    full = t.get('addr:full') or ''
    if full:
        full = re.sub(r'^(臺南市|台南市)', '', re.sub(r'^\d{3,6}', '', full)).strip()
        return full, False
    dd = t.get('addr:district') or t.get('addr:suburb') or d
    if st:
        if hn and not hn.endswith('號'): hn += '號'
        return (dd + st + hn), False
    return dd, True

BR_SUP = [('全聯', r'全聯|PX ?Mart|PaxMArt'), ('家樂福超市', r'家樂福.*(超市|market)|Carrefour ?Market'), ('美廉社', r'美廉社|Simple ?Mart'),
          ('楓康超市', r'楓康'), ('頂好超市', r'頂好|Wellcome'), ('喜互惠', r'喜互惠'), ('聖德科斯', r'聖德科斯|santa ?cruz'),
          ("city'super", r"city.?super"), ('Jasons', r'Jasons'), ('台糖量販', r'台糖'), ('農會超市', r'農會'),
          ('里仁', r'里仁'), ('主婦聯盟', r'主婦聯盟'), ('棉花田', r'棉花田'), ('無毒的家', r'無毒的家'), ('統一生機', r'統一生機'), ('大潤發', r'大潤發|RT-?Mart')]
INTRO = {
 '全聯': '全聯福利中心：蔬果、肉品、冷凍食品、乾貨調味料與日用品一次買齊，多數門市設有生鮮區。',
 '家樂福超市': '家樂福的社區型超市：生鮮蔬果、熟食便當、進口零食與調味料，商品比量販店精簡。',
 '美廉社': '社區小型超市：民生雜貨、飲料、乾貨與基本調味料，部分門市有少量蔬果。',
 '楓康超市': '中南部在地連鎖超市：生鮮、肉品、海鮮與熟食區較完整。',
 '頂好超市': '頂好超市：生鮮蔬果、肉品與日用品，現多改掛全聯招牌，請以現場為準。',
 '聖德科斯': '有機與天然食品超市：有機蔬果、雜糧、天然調味料與健康食品。',
 '里仁': '有機商店：有機蔬果、豆製品、天然醬油、醋與無添加調味料。',
 '主婦聯盟': '主婦聯盟生活消費合作社：在地農產、蔬果、米與安心調味料，部分商品需社員身分。',
 '棉花田': '有機生活館：有機雜糧、堅果、蔬果與天然調味料。',
 '無毒的家': '有機與無毒農產品專賣：蔬果、肉品與天然調味料。',
 '統一生機': '有機食品專賣：有機雜糧、飲品與調味料。',
 '農會超市': '農會超市：在地農產、米、蔬果與農特產伴手禮。',
}
BR_MART = [('Costco 好市多', r'好市多|costco', 'a'), ('家樂福量販', r'家樂福|carrefour', 'e'), ('IKEA 瑞典食品市集', r'ikea|宜家', 'e'),
           ('LOPIA', r'lopia', 'e'), ('大潤發', r'大潤發|rt-?mart', 'e'), ('大買家', r'大買家', 'l'), ('愛買', r'愛買|a\.?mart', 'l'),
           ('台糖量販', r'台糖', 'l'), ('唐吉訶德', r'唐吉訶德|don ?don|donki', 'e'), ('新光三越', r'新光三越', 'l'), ('遠東百貨', r'遠東百貨|大遠百', 'l'),
           ('南紡購物中心', r'南紡購物中心', 'l'), ('小北百貨', r'小北', 'l'), ('寶雅', r'寶雅', 'skip')]
INTRO_MART = {
 'Costco 好市多': '美式會員制倉儲賣場：大包裝肉品海鮮、烘焙、進口食品與調味料，需持會員卡入場。',
 '家樂福量販': '法系量販店：生鮮、熟食、進口食品與各國調味料專區，品項多、常有促銷。',
 'IKEA 瑞典食品市集': '瑞典家居賣場附設食品市集：瑞典肉丸、醬料、果醬、餅乾與冷凍食品。',
 'LOPIA': '日系超市：大份量肉品、日式熟食、壽司與日本進口調味料。',
 '大潤發': '量販店：生鮮、乾貨與日用品，已併入全聯集團。',
 '大買家': '本土量販店：生鮮、乾貨、日用品，價格平實。',
 '愛買': '本土量販店：生鮮與日用品。',
 '唐吉訶德': '日系驚安殿堂：日本零食、調味料、生鮮與熟食。',
 '新光三越': '百貨公司：地下樓層超市與美食街，可找到進口食材與精品調味料。',
 '南紡購物中心': '購物中心：附設超市與美食街。',
 '遠東百貨': '百貨公司：附設超市與美食街。',
 '小北百貨': '24 小時生活百貨：零食、乾貨、基本調味料與日用品。',
}

JUNK = r'屈臣氏|串珠|五金|特力屋(?!、好市多)|美樂家|誠品|眼鏡|銀行|回收|測試|公廁|入口|童裝|玩具|家具|檳榔|教室|咖啡|輕食|雞排|炸|魯味|滷味|鹽水雞|鹹水雞|飯糰|肉包|抓餅|關東煮|黑輪|綠豆湯|冰棒|壽司|米糕|吃到飽|豆漿店|蚵捲|麵|水餃|中央樓|翼樓|外賣店|FOCUS|戎舘|林百貨|PARK17|成大商場|輕鬆購|Flex|開南食品|蜜餞|旺來鄉|月津香|伊菓坊|茗茶|台鹽|黑橋牌|義美|瓜瓜園|鳳盒子|波斯優格|瑞麟|鴨肉|滋美軒'
def classify(t, n):
    sh = t.get('shop', ''); am = t.get('amenity', ''); br = t.get('brand', '') + ' ' + n
    if not sh and am != 'marketplace':
        if any(k in t for k in ('highway', 'public_transport', 'railway', 'route', 'type')) or am in ('parking', 'bus_station', 'toilets'): return None
        if not has(n, r'市場|全聯|好市多|愛買|醬油|醬園|烘焙材料'): return None
    if has(br, JUNK) and not has(n, r'生鮮'): return None
    if has(br, r'夜市|跳蚤|花市|玉市|二手|書|服飾|魚市場?之家|公車|機車|手機|汽車|停車|捷運|便利|7-?11|全家|萊爾富|OK ?mart|藥局|藥妝'):
        if not has(br, r'果菜|魚市場'): return None
    # 量販賣場
    for b, pat, k in BR_MART:
        if has(br, pat):
            if k == 'skip': return None
            if b == '家樂福量販' and has(br, r'超市|market|便利'): break
            if b == '大潤發' and sh not in ('supermarket', 'wholesale', 'department_store', 'mall', ''): break
            return ('mart', k, b, INTRO_MART.get(b, ''))
    if sh == 'wholesale' and has(n, r'食品|食材|生鮮|量販'): return ('mart', 'l', '批發・倉儲', '批發倉儲賣場：大包裝食材、餐飲業用品與調味料。')
    if sh == 'wholesale': return None
    if sh in ('department_store', 'mall'): return None
    # 超市
    for b, pat in BR_SUP:
        if has(br, pat):
            if b == '大潤發': return ('mart', 'e', '大潤發', INTRO_MART['大潤發'])
            if b == '台糖量販': return ('mart', 'l', '台糖量販', '台糖量販：生鮮、台糖肉品與日用品。')
            k = 'p' if b == '全聯' else ('o' if b in ('里仁', '主婦聯盟', '棉花田', '無毒的家', '統一生機', '聖德科斯') else 'c')
            return ('super', k, b, INTRO.get(b, ''))
    if has(n, r'農場'): return None
    if sh in ('health_food',) or has(n, r'有機|生機'):
        return ('super', 'o', '有機・天然食品', '有機與天然食品店：有機蔬果、雜糧與無添加調味料。')
    # 市場
    if am == 'marketplace' or has(n, r'市場$|市場[^賣]|黃昏市|早市|朝市'):
        if has(n, r'^市場|街$|路$|前$'): return None
        if has(n, r'果菜|魚市|肉品|批發|拍賣'): return ('market', 'w', '批發市場', '批發市場：清晨拍賣交易為主，部分攤位也零售。')
        if has(n, r'黃昏'): return ('market', 'h', '黃昏市場', '黃昏市場：下午到傍晚營業，下班後買菜的好去處。')
        if has(n, r'早市|朝市|晨'): return ('market', 'h', '早市', '早市：清晨到中午前營業。')
        if has(n, r'公有|零售|第[一二三四五六七八九十]'): return ('market', 'm', '公有零售市場', '公有零售市場：蔬果、肉攤、魚攤、熟食與雜貨，多數攤商上午營業。')
        return ('market', 'm', '傳統市場', '傳統市場：蔬果、肉攤、魚攤、熟食與雜貨，多數攤商上午營業。')
    if sh == 'greengrocer' or has(n, r'蔬果|果菜|青果|水果行'): return ('market', 'f', '蔬果行', '蔬果行：當季蔬菜與水果。')
    if sh == 'butcher' or has(n, r'肉舖|肉鋪|肉品|豬肉|牛肉店|雞肉'): return ('market', 'f', '肉舖', '肉舖：豬、牛、雞等生鮮肉品。')
    if sh == 'seafood' or has(n, r'海鮮|水產'): return ('market', 'f', '海鮮水產', '海鮮水產：漁獲、蝦貝與冷凍海鮮。')
    # 調味・食材
    if has(n, r'烘焙材料|烘焙原料|烘焙器材|食品原料') or sh == 'baking': return ('spice', 'b', '烘焙材料', '烘焙材料行：麵粉、奶油、糖、香草、可可與烘焙器具。')
    if sh == 'spices' or has(n, r'香料|調味|醬油|醬園|醬油|醋|辣椒|麻油|胡麻'): return ('spice', 's', '調味料・醬料', '調味料專賣：醬油、醋、香料、辣椒醬與各式醬料。')
    if has(n, r'烏魚子'): return ('spice', 's', '烏魚子・海味', '烏魚子與海味乾貨專賣。')
    if sh in ('food', 'grocery', 'general', 'spices', 'deli') and has(n, r'商行$|食品行$|號$') and not has(n, r'南北貨|乾貨'): return ('spice', 's', '食品行・商號', '傳統食品商行：乾貨、雜糧與調味料（品項請以店家為準）。')
    if has(n, r'南北貨|乾貨|蔘藥|參藥|海味'): return ('spice', 's', '南北貨・乾貨', '南北貨乾貨行：香菇、蝦米、干貝、中藥材與傳統調味料。')
    if has(n, r'進口|異國|印尼|越南|泰國|東南亞|日本|韓國|義大利|歐洲|ASEAN|Asia|起司|cheese'):
        return ('spice', 'i', '進口・異國食材', '進口與異國食材：各國醬料、香料、零食與罐頭。')
    if has(n, r'米行|碾米|米糧|雜糧'): return ('spice', 's', '米糧・雜糧行', '米糧行：各式米、雜糧與豆類。')
    if sh == 'farm' and has(n, r'水果|果'): return ('market', 'f', '蔬果行', '蔬果行：當季蔬菜與水果。')
    if has(n, r'鮮乳|牧場'): return ('market', 'f', '鮮乳・蛋品', '在地鮮乳與乳製品。')
    if sh == 'supermarket' or has(n, r'超市|生鮮'):
        if has(n, r'生鮮|超市|大統|俗俗的賣|樂家康|萬家福|北海道|supermart|MILAS|麻農'): return ('super', 'c', '在地生鮮超市', '在地生鮮超市：蔬果、肉品、海鮮與民生雜貨，價格親民。')
        return ('super', 'c', '社區小超市・雜貨百貨', '社區型小超市：民生雜貨、零食飲料與基本調味料。')
    if sh in ('grocery', 'general') or (sh == 'food' and has(n, r'雜貨|商店|柑仔店|商號')): return ('spice', 's', '雜貨店・柑仔店', '雜貨店：乾貨、罐頭、調味料與民生用品。')
    return None

SP = {'Costco 好市多': ('i', '量販進口調味區', '美式倉儲：大罐裝香料、橄欖油、義大利麵醬、BBQ 醬與各國調味料。'),
      '家樂福量販': ('i', '量販進口調味區', '量販店調味料區：日韓醬料、東南亞香料、西式香草與大包裝調味料。'),
      '新光三越': ('i', '百貨超市', '百貨地下超市：進口醬料、精品油醋、日本調味料。'),
      '愛買': ('i', '量販進口調味區', '量販店調味料區：醬油、醋、香料與大包裝調味料。'),
      '里仁': ('n', '天然・有機調味', '有機商店：天然釀造醬油、醋、味噌、海鹽與無添加調味料。'),
      '主婦聯盟': ('n', '天然・有機調味', '合作社：安心醬油、味醂、黑糖與天然調味料。'),
      '聖德科斯': ('n', '天然・有機調味', '有機超市：有機醬油、海鹽、香料與天然調味料。'),
      '無毒的家': ('n', '天然・有機調味', '天然醬油、醋與無添加調味料。'),
      '棉花田': ('n', '天然・有機調味', '有機雜糧與天然調味料。')}
for r in D:
    t = r['t']; n0 = t.get('name', '')
    m = re.search(r'家樂福\s*(\S{2,6}?店)', n0)
    if m and (t.get('amenity') in ('parcel_locker', 'atm', 'parking', 'bicycle_rental') or t.get('shop') == 'mall'):
        r['t'] = {'shop': 'supermarket', 'name': '家樂福 ' + m[1].replace('台南安平', '安平'), 'brand': '家樂福'}; r['named'] = 1
    elif re.fullmatch(r'家樂福', n0): r['named'] = 0
    else: r['named'] = 1
D.sort(key=lambda r: -r['named'])
MKT_SP = r'水仙宮|東菜市|鴨母寮|西市場|永樂市場'
out = collections.defaultdict(list); seen = set(); unc = collections.Counter()
for r in D:
    t = r['t']; n = nm(t)
    if not n: continue
    c = classify(t, n)
    if not c: unc[(t.get('shop') or t.get('amenity'))] += 1; continue
    mode, k, sub, intro = c
    base = re.sub(r'[（(].*?[)）]|\s', '', n)
    dup = False
    for (m2, b2, la, lo) in seen:
        lim = 0.006 if sub in ('Costco 好市多', '批發市場') else 0.004
        if m2 == mode and (b2 == base or (sub == 'Costco 好市多' and '好市多' in b2) or (sub == '家樂福量販' and '家樂福' in b2)) and abs(la - r['lat']) < lim and abs(lo - r['lon']) < lim: dup = True; break
    if dup: continue
    seen.add((mode, base, r['lat'], r['lon']))
    if sub == 'Costco 好市多': n = '好市多 台南店'
    a, ap = addr(t, r['d'])
    f = []
    h = hours(t.get('opening_hours', ''))
    if h: f.append(['營業時間', h])
    ph = t.get('phone') or t.get('contact:phone')
    if ph: f.append(['電話', ph.replace('+886 ', '0').replace('+886-', '0').replace('+886', '0')])
    web = t.get('website') or t.get('contact:website') or t.get('contact:facebook')
    if web and web.startswith('http'): f.append(['網站', web])
    if t.get('brand') and t.get('brand') not in n: f.append(['品牌', t['brand']])
    out[mode].append([n, r['lat'], r['lon'], k, sub, a, intro, f, h, 1 if ap else 0])
    if mode == 'market' and has(n, MKT_SP) and not any(x[0] == n for x in out['spice']):
        out['spice'].append([n, r['lat'], r['lon'], 'm', '市場南北貨・乾貨攤', a, '老市場裡的南北貨、乾貨與調味料攤：香菇、蝦米、干貝、辛香料、醬油與傳統醬料。', f, h, 1 if ap else 0])
    if sub in SP and not (sub == '新光三越' and not has(n, r'新天地|小西門|中山')):
        k2, s2, i2 = SP[sub]; out['spice'].append([n, r['lat'], r['lon'], k2, s2, a, i2, f, h, 1 if ap else 0])
for m, L in out.items():
    L.sort(key=lambda x: (x[3], x[4], x[0]))
    json.dump(L, open(f'{outdir}/{m}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print(m, len(L), collections.Counter((x[3], x[4]) for x in L).most_common())
print('unclassified', unc.most_common(15))
