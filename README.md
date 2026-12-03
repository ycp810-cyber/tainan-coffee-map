# 台南咖啡地圖 App

## 方法一：PWA（最快，免上架）
把 `www/` 整個資料夾放到任何 HTTPS 網站（例如 GitHub Pages、Netlify、Cloudflare Pages）。
- iPhone：用 Safari 開網址 → 分享 → 加入主畫面
- Android：用 Chrome 開網址 → 選單 → 安裝應用程式
裝好後全螢幕執行，第一次開過之後離線也能用。

本機試看：`npm run serve`，手機與電腦同一個 Wi-Fi，開 http://<電腦IP>:8080
（定位與安裝需要 HTTPS，本機試看時這兩項可能不能用）

## 方法二：原生 App（Capacitor）
需要：iOS → 完整 Xcode（App Store 下載）＋ CocoaPods；Android → Android Studio。
```
npm install
npm run ios       # 或 npm run android
```
之後在 Xcode / Android Studio 按執行即可裝到手機。

## 注意
- 「會去／不會去／評星」標記存在手機本身（localStorage），App 版不會跟 Claude 雲端同步。
- 定位：原生版要在 Info.plist 加 NSLocationWhenInUseUsageDescription，Android 加定位權限。
