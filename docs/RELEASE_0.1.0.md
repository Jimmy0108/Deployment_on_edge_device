# LIMO T35 0.1.0 修正與驗證

| 場景 | 呼叫與驗證規則 |
|---|---|
| 語音等待確認時開啟 Android Auto 或 CarPlay | setPhoneView 呼叫 wakeNavigation.cancel，終止收音、朗讀、請求及語音候選。清除候選前比對路線參照。 |
| 朗讀後另外開啟手動文字規劃 | finishUtterance 解析「正確」或「重新輸入」，兩種回覆都須通過 voiceRouteIsCurrent。它檢查路線參照、對話框、畫面、規劃中、行駛、急停與鎖定。舊回覆無法提交路線或打開另一個表單。 |
| NX 逾時、回覆無效或等待期間內容變更 | 語音 adapter 的 plan 等待一次 requestTextStopOrder。收到回覆後先核對 session、路線與表單，再用 buildPlan 驗證。通過才交出表單並讓 prepareRoute 顯示已驗證路線。若逾時或驗證失敗，保留可編輯辨識文字並顯示錯誤。 |

純文字規劃、快取及 ROS 2 通訊協定沿用同一路徑。語音仍向規劃端發送一次請求。瀏覽器回歸使用 KWS、ASR、TTS 及 NX 替身，ROS 2 則以本機 peer 驗證 topic 請求與回覆。車輛運動由瀏覽器模擬。

## 延伸入口

- 語音請從 site/wake-navigation.js 與 site/app.js 的 adapter 開始追。擴充全頁模式時，使用同一個取消入口。
- buildPlan 建立跨樓路段，advance 推進模擬時間，boundaryDecision 在適當的路段邊界交接候選計畫。 [現有導航邏輯](NAVIGATION_LOGIC.md)
- limo_t35.cli:main 建立 HTTP 與選用的 TLS 監聽。ROS 2 包裝於 ros_planner.py，speech_asr.py 和 kws_service.py 管理語音子程序。模型與憑證由部署機管理。

## 重跑

安裝 wheel 後執行 `python -m unittest discover -s tests`。使用 Node.js 24 執行 `node --test tests/*.test.mjs`。瀏覽器回歸以 Chrome DevTools Protocol 執行，將套件伺服器開在 8877、Chrome 用 --autoplay-policy=no-user-gesture-required --remote-debugging-port=9223 啟動，執行 `node tests/kws-browser-capture.mjs /path/to/evidence`。

[瀏覽器測試截圖](evidence/v0.1.0) 包含喚醒、等待確認、確認後模擬導航、投影畫面取消、保留新表單及 NX 逾時。

## NX 實機文字規劃

T35 使用 Ubuntu 22.04 與 ROS 2 Humble，從乾淨環境安裝 wheel 後向同一區網的 NX 規劃端取得三次即時回覆。T35 設定 ROS_LOCALHOST_ONLY=0，依照現場預設 domain 以 std_msgs/msg/String 使用 /ornith/nav/request 和 /ornith/nav/response。輸入「我要先去藥局，再去檢驗中心」，三次皆回傳「藥局 → 檢驗中心」。

| 試次 | 本機 HTTP API 往返 | ROS 2 發送到收到回覆 |
|---|---:|---:|
| 1 | 549.4 ms | 545.3 ms |
| 2 | 751.7 ms | 747.9 ms |
| 3 | 818.5 ms | 816.8 ms |
| 沿用第 3 次回覆 | 2.4 ms | 本次沿用快取 |

HTTP API 往返從本機送出 HTTP 請求到完整讀取 JSON，涵蓋 ROS 2 往返，不含瀏覽器路線渲染。快取回覆沿用第 3 次的 request ID 與原始 ROS 2 計時。此基準只有三次即時樣本。Humble 診斷工具發現 topic 時曾輸出 DDS 解碼警告，文字請求實測均成功。 [原始測量資料](evidence/v0.1.0/nx-round-trip.json)
