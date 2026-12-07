# Deployment on Edge Device｜LIMO 部署總覽

這個專案把院內導航座艙和邊緣規劃服務接在一起。T35 負責操作畫面、文字與語音輸入，以及跨樓導航模擬。Orin NX 透過 ROS 2 接收文字，回傳建議拜訪順序，座艙等使用者確認才開始導航。

[快速安裝 T35](#在-ubuntu-跑起來) · [雙機 Quick Start](docs/QUICK_START_DUAL_DEVICE.md) · [第三方部署與驗收手冊](docs/THIRD_PARTY_DEPLOYMENT.md) · [Orin NX 規劃端](#專案分支與版本) · [部署與語音設定](docs/DEPLOYMENT.md) · [查看實測數據](docs/RELEASE_0.1.0.md#nx-實機文字規劃)

![LIMO T35 座艙首頁，左側是車況與 3D 車體，右側是樓層地圖](docs/evidence/operation/cockpit.png)

## 目前的整合成果

- **座艙操作**可以直接點 B1、1F、2F 地圖選房間，也可輸入文字或用「小蔣」喚醒。跨樓導航會顯示預估等候和電梯倒數。
- **T35 與 NX 已連通**。實測「我要先去藥局，再去檢驗中心」收到相同順序，三次無快取的本機 API 往返約 **549–819 ms**。 [測試數據與計時範圍](docs/RELEASE_0.1.0.md#nx-實機文字規劃)
- **兩端可分開部署**。T35 提供 Python wheel，Orin NX 提供 ROS 2 Jazzy 原始碼封裝。各分支的用途和下載入口列在頁尾。 [前往分支與版本](#專案分支與版本)

## 在畫面上怎麼操作

### 1. 先選想去的地方

點 **文字規劃**，輸入一句話，或從輸入框下方的樓層清單點選地點。也可以點 **開始錄音**，先看辨識文字，再決定要不要修改。右圖是 390 px 窄螢幕下的畫面。

<p><img src="docs/evidence/operation/text-and-voice-input.png" alt="桌面版文字規劃窗口，含文字輸入、錄音與樓層地點清單" width="68%"> <img src="docs/evidence/operation/mobile-planner.png" alt="窄螢幕下的文字規劃窗口" width="21%"></p>

### 2. 看清楚順序，再開始導航

按 **送出規劃**，NX 會透過 ROS 2 回傳拜訪順序。下圖是實際 NX 回覆，依序去 **藥局 → 檢驗中心**。畫面同時顯示站點和往返耗時，確認無誤後按 **確認並開始導航**。

![實際 NX 回覆的兩站路線，畫面顯示順序與 ROS 2 往返時間](docs/evidence/operation/nx-route-confirmation.png)

### 3. 跨樓時，留意電梯倒數

也可以直接從 **B1、1F 或 2F** 地圖點房間。下圖以從 1F 前往 B1 後勤收發站為例。左圖是出發前的預估等候，右圖是模擬車到電梯口後的倒數。

<p><img src="docs/evidence/operation/b1-route-preview.png" alt="選擇 B1 後勤收發站，顯示跨樓路線和預估等候時間" width="48%"> <img src="docs/evidence/operation/elevator-wait.png" alt="模擬車在 1F 電梯口等待，畫面顯示剩餘秒數" width="48%"></p>

### 4. 手不方便操作時，說「小蔣」

啟用語音喚醒並允許麥克風後，說「小蔣」。聽到提示後再說目的地，座艙會唸出站點順序。回答「正確」才會開始模擬導航，回答「重新輸入」可重說。下圖來自瀏覽器回歸測試，音訊及辨識回覆使用測試資料。 [語音設定](docs/VOICE_NAVIGATION.md) · [喚醒參數](docs/KWS_PARAMETERS.md)

<p><img src="docs/evidence/v0.1.0/02-awake-text-input.png" alt="喚醒後開啟文字規劃，提示說出導航地點" width="48%"> <img src="docs/evidence/v0.1.0/03-route-awaits-confirmation.png" alt="兩站路線已顯示，等待使用者語音確認" width="48%"></p>

<details>
<summary>看看 Android Auto 連線畫面</summary>

從底部選單開啟 **Android Auto**，可查看手機與 DHU 連線狀態。DHU 由 Android SDK 另外安裝。 [DHU 安裝說明](docs/VOICE_DHU_INSTALL_LOG.md)

![座艙的 Android Auto 與 DHU 連線面板](docs/evidence/operation/android-auto.png)

</details>

## 在 Ubuntu 跑起來

首次部署可先讀[第三方部署、啟動與驗收手冊](docs/THIRD_PARTY_DEPLOYMENT.md)，其中整理了單機／雙機模式、外部依賴、停止方式和逐層驗收。

準備 Python 3.10 以上及 `python3-venv`。從 [T35 v0.1.0 Release](https://github.com/Jimmy0108/Deployment_on_edge_device/releases/tag/limo-t35-v0.1.0) 下載 wheel 和 `SHA256SUMS`，再到下載目錄執行以下指令。

```bash
sha256sum -c SHA256SUMS
python3 -m venv .venv-limo
.venv-limo/bin/python -m pip install ./limo_t35-0.1.0-py3-none-any.whl
.venv-limo/bin/limo-t35 --check
.venv-limo/bin/limo-t35 --no-browser
```

在瀏覽器開啟 `http://127.0.0.1:8765/`，先點一個房間試走。地圖和車輛運動由瀏覽器模擬，可單獨使用。要接 NX、啟用語音辨識或從手機錄音，再依手冊設定 ROS 2、模型與 HTTPS。 [部署手冊](docs/DEPLOYMENT.md)

## 專案怎麼接在一起

| 畫面操作 | 系統處理 |
|---|---|
| 點地圖、確認或更新任務 | JavaScript 建立路段並模擬車輛移動、轉向和電梯進度。行駛中更新任務時，驗證候選路線後依路段狀態交接。 [導航邏輯](docs/NAVIGATION_LOGIC.md) |
| 送出文字規劃 | Python 服務以 ROS 2 `std_msgs/msg/String` 送到 `/ornith/nav/request`，從 `/ornith/nav/response` 取得順序。 [NX 實測](docs/RELEASE_0.1.0.md#nx-實機文字規劃) |
| 用語音選目的地 | sherpa-onnx 偵測喚醒詞，Breeze ASR 25 搭配 OpenVINO 辨識地點，規劃後等待使用者確認。 [語音確認與取消](docs/KWS_DIALOG_LIFECYCLE.md) |

## 專案分支與版本

| 裝置 | 用途與取得方式 | 版本狀態 |
|---|---|---|
| **T35** | 車機座艙、語音輸入與導航模擬。Python 與網頁原始碼在 [main 的 src/limo_t35](src/limo_t35)。 | [v0.1.0 GitHub Release](https://github.com/Jimmy0108/Deployment_on_edge_device/releases/tag/limo-t35-v0.1.0) 提供 wheel 與 SHA-256 校驗檔。 |
| **Orin NX** | 接收 T35 的 ROS 2 文字規劃請求並回傳站點順序。上線套件、NX 資料整理摘要和操作說明見 [Orin NX 分支首頁](https://github.com/Jimmy0108/Deployment_on_edge_device/tree/limo-orin_nx-v0.1.0#readme)。 | [v0.1.0 GitHub Release](https://github.com/Jimmy0108/Deployment_on_edge_device/releases/tag/limo-orin_nx-v0.1.0) 提供原始碼封裝和 SHA-256 校驗檔。解壓後用 `colcon build` 建置。 |
| **NUC** | [`limo-nuc-v0.0.0`](https://github.com/Jimmy0108/Deployment_on_edge_device/tree/limo-nuc-v0.0.0) 為預留分支。 | 等待專案內容。 |

T35 與 Orin NX 的連線已實測。先在 NX 啟動規劃節點，再從 T35 網頁送出「我要先去藥局，再去檢驗中心」，即可核對兩站順序和往返時間。 [T35 建置與發行](docs/DEPLOYMENT.md#開發與發行)
