# 台南買菜地圖（製作中）

沿用台南美食地圖的 3D 城市引擎，分成四頁：超市、傳統市場、量販賣場（美式／歐日式）、調味料・食材行。

- `city.json`：3D 建築、道路與水系資料（跟美食地圖一樣）
- `tools/overpass-query.txt`：在 overpass-turbo.eu 抓台南店家用的查詢
- `tools/extract.py`：從台灣 OSM 檔（.pbf）抽出台南的店家
- `tools/classify.py`：把店家分成四頁和各分類，輸出 `m/<頁>.json`
- `tools/xform.py`：把美食地圖的 index.html 改成買菜地圖

店家資料：OpenStreetMap（maps.mail.ru Overpass 鏡像，2026/12 擷取），由 tools/merge.py 合併、tools/classify.py 分類。
已發佈為 Claude artifact「台南買菜地圖」。
