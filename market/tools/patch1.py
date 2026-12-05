s=open('classify.py').read()
def R(a,b):
    global s
    assert s.count(a)==1,a[:60]
    s=s.replace(a,b)
R("""def classify(t, n):
    sh = t.get('shop', ''); am = t.get('amenity', ''); br = t.get('brand', '') + ' ' + n
""","""JUNK = r'屈臣氏|串珠|五金|特力屋(?!、好市多)|美樂家|誠品|眼鏡|銀行|i郵箱|回收|測試|公廁|入口|童裝|玩具|家具|檳榔|教室|咖啡|輕食|雞排|炸|魯味|滷味|鹽水雞|鹹水雞|飯糰|肉包|抓餅|關東煮|黑輪|綠豆湯|冰棒|壽司|米糕|吃到飽|豆漿店|蚵捲|麵|水餃|中央樓|翼樓|外賣店|FOCUS|戎舘|林百貨|PARK17|成大商場|輕鬆購|Flex|開南食品|蜜餞|旺來鄉|月津香|伊菓坊|茗茶|台鹽|黑橋牌|義美|瓜瓜園|鳳盒子|波斯優格|瑞麟|鴨肉|滋美軒'
def classify(t, n):
    sh = t.get('shop', ''); am = t.get('amenity', ''); br = t.get('brand', '') + ' ' + n
    if not sh and am != 'marketplace':
        if any(k in t for k in ('highway', 'public_transport', 'railway', 'route', 'type')) or am in ('parking', 'bus_station', 'toilets'): return None
        if not has(n, r'市場|全聯|好市多|愛買|醬油|醬園|烘焙材料'): return None
    if has(br, JUNK): return None
""")
R("""    if sh in ('department_store', 'mall'):
        return ('mart', 'l', '百貨・購物中心', '百貨或購物中心，部分附設超市或食品館。')""","""    if sh in ('department_store', 'mall'): return None""")
R("""    if sh == 'wholesale': return ('mart', 'l', '批發・倉儲', '批發倉儲賣場：大包裝食材、餐飲業用品與調味料。')""","""    if sh == 'wholesale' and has(n, r'食品|食材|生鮮|量販'): return ('mart', 'l', '批發・倉儲', '批發倉儲賣場：大包裝食材、餐飲業用品與調味料。')
    if sh == 'wholesale': return None""")
R("""('新光三越', r'新光三越', 'l'), ('遠東百貨', r'遠東|遠百', 'l'),
           ('南紡購物中心', r'南紡', 'l'), ('大遠百', r'大遠百', 'l'), ('三井 Outlet', r'三井', 'l'),""","""('新光三越', r'新光三越', 'l'), ('遠東百貨', r'遠東百貨|大遠百', 'l'),
           ('南紡購物中心', r'南紡購物中心', 'l'),""")
R("""'南紡購物中心': '購物中心：附設超市與大型商場。',""","""'南紡購物中心': '購物中心：附設超市與美食街。',
 '遠東百貨': '百貨公司：附設超市與美食街。',
 '小北百貨': '24 小時生活百貨：零食、乾貨、基本調味料與日用品。',""")
R("""    if sh == 'supermarket': return ('super', 'c', '其他超市', '超市：生鮮、乾貨與日用品。')""","""    if sh == 'supermarket' or has(n, r'超市|生鮮'):
        if has(n, r'生鮮|超市|大統|俗俗的賣|樂家康|萬家福|北海道|supermart|MILAS|麻農'): return ('super', 'c', '在地生鮮超市', '在地生鮮超市：蔬果、肉品、海鮮與民生雜貨，價格親民。')
        return ('super', 'c', '社區小超市・雜貨百貨', '社區型小超市：民生雜貨、零食飲料與基本調味料。')""")
R("""('全聯', r'全聯|PX ?Mart')""","""('全聯', r'全聯|PX ?Mart|PaxMArt')""")
R("""    if sh in ('health_food',) or has(n, r'有機|生機'):""","""    if has(n, r'農場'): return None
    if sh in ('health_food',) or has(n, r'有機|生機'):""")
R("""    if sh == 'seafood' or has(n, r'海鮮|水產|漁'):""","""    if sh == 'seafood' or has(n, r'海鮮|水產'):""")
R("""    if has(n, r'南北貨|乾貨|蔘藥|參藥|海味|行$'): return""","""    if has(n, r'南北貨|乾貨|蔘藥|參藥|海味|烏魚子') or (sh in ('food', 'grocery', 'general', 'spices', 'deli') and has(n, r'商行$|食品行$|號$')): return""")
R("""    if sh == 'deli' or has(n, r'進口|異國|印尼|越南|泰國|東南亞|日本|韓國|美式|義大利|歐洲|ASEAN|Asia'):""","""    if has(n, r'進口|異國|印尼|越南|泰國|東南亞|日本|韓國|義大利|歐洲|ASEAN|Asia|起司|cheese'):""")
R("""    if sh in ('rice',) : return ('spice', 's', '米糧行', '米糧行：各式米、雜糧與豆類。')
    if sh in ('nuts', 'dairy', 'cheese', 'frozen_food', 'farm'):
        return ('spice', 'i', {'nuts': '堅果雜糧', 'dairy': '乳品', 'cheese': '起司', 'frozen_food': '冷凍食品', 'farm': '農產直售'}[sh], '')""","""    if has(n, r'米行|碾米|米糧|雜糧'): return ('spice', 's', '米糧・雜糧行', '米糧行：各式米、雜糧與豆類。')
    if sh == 'farm' and has(n, r'水果|果'): return ('market', 'f', '蔬果行', '蔬果行：當季蔬菜與水果。')
    if has(n, r'鮮乳|牧場'): return ('market', 'f', '鮮乳・蛋品', '在地鮮乳與乳製品。')""")
R("""    if sh in ('grocery', 'food', 'general'): return ('spice', 's', '雜貨・食品行', '雜貨食品行：乾貨、罐頭、調味料與民生用品。')""","""    if sh in ('grocery', 'general') or (sh == 'food' and has(n, r'雜貨|商店|柑仔店|商號')): return ('spice', 's', '雜貨店・柑仔店', '雜貨店：乾貨、罐頭、調味料與民生用品。')""")
R("""        if has(n, r'果菜|魚市|肉品|批發|拍賣'):""","""        if has(n, r'^市場|街$|路$|前$'): return None
        if has(n, r'果菜|魚市|肉品|批發|拍賣'):""")
R("""    key = (mode, n, round(r['lat'], 3), round(r['lon'], 3))
    if key in seen: continue
    seen.add(key)""","""    base = re.sub(r'[（(].*?[)）]|\\s', '', n)
    dup = False
    for (m2, b2, la, lo) in seen:
        lim = 0.006 if sub in ('Costco 好市多', '批發市場') else 0.0035
        if m2 == mode and (b2 == base or (sub == 'Costco 好市多' and '好市多' in b2)) and abs(la - r['lat']) < lim and abs(lo - r['lon']) < lim: dup = True; break
    if dup: continue
    seen.add((mode, base, r['lat'], r['lon']))
    if sub == 'Costco 好市多': n = '好市多 台南店'""")
R("""    out[mode].append([n, r['lat'], r['lon'], k, sub, a, intro, f, h, 1 if ap else 0])""","""    out[mode].append([n, r['lat'], r['lon'], k, sub, a, intro, f, h, 1 if ap else 0])
    if sub in SP and not (sub == '新光三越' and not has(n, r'新天地|小西門|中山')):
        k2, s2, i2 = SP[sub]; out['spice'].append([n, r['lat'], r['lon'], k2, s2, a, i2, f, h, 1 if ap else 0])""")
R("""out = collections.defaultdict(list)""","""SP = {'Costco 好市多': ('i', '量販進口調味區', '美式倉儲：大罐裝香料、橄欖油、義大利麵醬、BBQ 醬與各國調味料。'),
      '家樂福量販': ('i', '量販進口調味區', '量販店調味料區：日韓醬料、東南亞香料、西式香草與大包裝調味料。'),
      '新光三越': ('i', '百貨超市', '百貨地下超市：進口醬料、精品油醋、日本調味料。'),
      '愛買': ('i', '量販進口調味區', '量販店調味料區：醬油、醋、香料與大包裝調味料。'),
      '里仁': ('n', '天然・有機調味', '有機商店：天然釀造醬油、醋、味噌、海鹽與無添加調味料。'),
      '主婦聯盟': ('n', '天然・有機調味', '合作社：安心醬油、味醂、黑糖與天然調味料。'),
      '聖德科斯': ('n', '天然・有機調味', '有機超市：有機醬油、海鹽、香料與天然調味料。'),
      '無毒的家': ('n', '天然・有機調味', '天然醬油、醋與無添加調味料。'),
      '棉花田': ('n', '天然・有機調味', '有機雜糧與天然調味料。')}
out = collections.defaultdict(list)""")
open('classify.py','w').write(s)
print('patched')
