# LIMO 雙設備部署與導航座艙

T35 提供醫院導航座艙與語音介面；Orin NX 透過 ROS 2 接收文字，使用本機 LLM 整理站點順序。使用者確認後，T35 才開始**瀏覽器中的導航模擬**。

![LIMO T35 座艙首頁，包含車況、3D 車體與樓層地圖](docs/evidence/operation/cockpit.png)

> **目前範圍：**T35 地圖移動、路段交接和電梯等待為瀏覽器模擬；NX 文字規劃已做雙機測試。這不是實車 Nav2、碰撞避免或功能安全驗收。

## 先看你要跑哪一種

| 模式 | 需要的設備 | 能做什麼 | 開始方式 |
|---|---|---|---|
| **T35 單機模擬** | T35／Ubuntu／Python | 瀏覽樓層地圖、選地點、預覽並模擬導航 | 依下方「快速啟動 T35」 |
| **雙機文字規劃** | A：T35 + ROS 2 Humble；B：Orin NX + ROS 2 Jazzy、llama.cpp 和模型 | T35 送出文字，NX 回傳站點順序，使用者確認後在地圖模擬 | [雙機 Quick Start](docs/QUICK_START_DUAL_DEVICE.md) |
| **語音輸入** | T35 + KWS/ASR 套件與模型；使用 NX 做文字規劃時也需要 B 電腦；其他裝置錄音需信任 HTTPS | 喚醒、語音轉文字、地點確認；可接雙機文字規劃 | [語音部署與操作](docs/VOICE_NAVIGATION.md) |

**部署前要知道：**GitHub Release 不含 NX 的 LLM 權重與 `llama-server` 執行檔。指定模型權重目前需向有權限的持有人取得，並核對文件列出的 SHA-256。語音模型及 TLS 憑證也需在部署裝置另行準備。[外部依賴與完整驗收清單](docs/THIRD_PARTY_DEPLOYMENT.md#發行檔與外部依賴)

**已記錄的基準環境：**T35 為 Ubuntu 22.04／x86-64／ROS 2 Humble；Orin NX 為 Ubuntu 24.04／aarch64／ROS 2 Jazzy。其他 Ubuntu 版本及硬體組合尚未在此 repo 的驗收紀錄中確認。

## 快速啟動 T35

從 [T35 v0.1.0 Release](https://github.com/Jimmy0108/Deployment_on_edge_device/releases/tag/limo-t35-v0.1.0) 下載 wheel 和 `SHA256SUMS`，在下載目錄執行：

```bash
sha256sum -c SHA256SUMS
python3 -m venv .venv-limo
.venv-limo/bin/python -m pip install --no-index ./limo_t35-0.1.0-py3-none-any.whl
.venv-limo/bin/limo-t35 --check
.venv-limo/bin/limo-t35 --no-browser
```

在同一台電腦開啟 <http://127.0.0.1:8765/>，點選地圖上的地點並查看模擬路線。終端機按 `Ctrl+C` 可停止服務。

這是**單機地圖模擬**。要連接 NX 文字規劃，T35 需使用能讀取系統 ROS 2 套件的 venv，並設定 DDS 網路；請依 [雙機 Quick Start](docs/QUICK_START_DUAL_DEVICE.md) 操作，勿直接沿用上面的單機指令。

## 功能速覽

- **樓層地圖：**可在 B1、1F、2F 選擇房間並預覽跨樓路線；電梯等候時間及倒數目前是模擬顯示。
- **動態路線交接：**行駛中更新任務時，先驗證候選路線，再依目前模擬路段狀態決定交接時機。[路段交接邏輯](docs/NAVIGATION_LOGIC.md)
- **語音與 KWS：**支援喚醒後輸入地點、顯示順序並等待使用者確認；回歸測試截圖使用測試音訊及辨識回覆。[語音流程](docs/KWS_DIALOG_LIFECYCLE.md)
- **Android Auto：**介面提供手機／DHU 連線狀態面板；DHU 需另從 Android SDK 安裝。[DHU 安裝記錄](docs/VOICE_DHU_INSTALL_LOG.md)

## 操作預覽

### 輸入地點並確認規劃

可輸入文字、從地點清單選取，或開始錄音查看辨識結果。規劃回覆後會先顯示路線，需由使用者確認才開始模擬。

<p><img src="docs/evidence/operation/text-and-voice-input.png" alt="桌面版文字規劃窗口，含文字輸入、錄音與地點清單" width="68%"> <img src="docs/evidence/operation/mobile-planner.png" alt="窄螢幕下的文字規劃窗口" width="21%"></p>

實際 NX 回覆範例：藥局 → 檢驗中心。往返時間顯示在確認畫面；數據和計時邊界見[量測紀錄](docs/RELEASE_0.1.0.md#nx-實機文字規劃)。

![NX 回傳的兩站順序和使用者確認按鈕](docs/evidence/operation/nx-route-confirmation.png)

### 跨樓導航與電梯等待

跨樓路線會顯示預估等候和模擬倒數。這是介面中的模擬時間，不代表實際電梯服務連線。

<p><img src="docs/evidence/operation/b1-route-preview.png" alt="跨樓路線預覽和預估電梯等候時間" width="48%"> <img src="docs/evidence/operation/elevator-wait.png" alt="模擬電梯等待時的剩餘秒數" width="48%"></p>

### 語音喚醒流程

下圖來自瀏覽器回歸測試，語音辨識與回覆使用測試資料；實際語音部署方式見[語音文件](docs/VOICE_NAVIGATION.md)。

<p><img src="docs/evidence/v0.1.0/02-awake-text-input.png" alt="喚醒後等待使用者說出導航地點" width="48%"> <img src="docs/evidence/v0.1.0/03-route-awaits-confirmation.png" alt="語音規劃結果等待使用者確認" width="48%"></p>

<details>
<summary>查看 Android Auto／DHU 面板</summary>

![座艙的 Android Auto 與 DHU 連線面板](docs/evidence/operation/android-auto.png)

</details>

## 雙機如何合作

```text
A · T35 座艙                         B · Orin NX
使用者輸入文字                       ROS 2 Jazzy nav_node
       │                                      │
       └── ROS 2 /ornith/nav/request ────────►│
                                              ├── llama-server + 外部模型
       ◄── ROS 2 /ornith/nav/response ────────┘
顯示順序 → 使用者確認 → 瀏覽器導航模擬
```

此圖描述目前已記錄的文字規劃路徑。詳細的環境、模型校驗、建置指令、逐步驗收與故障排查見[雙機 Quick Start](docs/QUICK_START_DUAL_DEVICE.md)及[第三方部署手冊](docs/THIRD_PARTY_DEPLOYMENT.md)。

## 技術與驗證摘要

| 部分 | 使用技術／目前驗證 |
|---|---|
| T35 座艙 | Python HTTP 服務、HTML/CSS/JavaScript、Three.js；Release 提供 Python wheel。 |
| NX 規劃端 | ROS 2 Jazzy Python package、`std_msgs/msg/String`、本機 llama.cpp HTTP completion。 |
| 跨機通訊 | T35 ROS 2 Humble 與 NX Jazzy，使用 `/ornith/nav/request` 和 `/ornith/nav/response`。 |
| 效能 | 已記錄三次無 T35 回覆快取的雙機文字規劃結果；樣本少，不能代表長期效能分布。[原始數據與測量範圍](docs/RELEASE_0.1.0.md#nx-實機文字規劃) |
| 未宣稱 | 真實機器人 Nav2、動態避障、電梯硬體整合及安全認證未由本 README 所列測試驗收。 |

## 分支與 Release

| 分支 | 用途 | 目前狀態 |
|---|---|---|
| [`main`](https://github.com/Jimmy0108/Deployment_on_edge_device/tree/main) | 專案總覽、T35 座艙、文件與 Release 導覽 | T35 v0.1.0 wheel 可下載。 |
| [`limo-orin_nx-v0.1.0`](https://github.com/Jimmy0108/Deployment_on_edge_device/tree/limo-orin_nx-v0.1.0) | Orin NX ROS 2 規劃端、部署手冊及 NX 資料整理 | v0.1.0 Release 提供 ROS 2 原始碼封裝；不含模型與 llama.cpp 執行檔。 |
| [`limo-nuc-v0.0.0`](https://github.com/Jimmy0108/Deployment_on_edge_device/tree/limo-nuc-v0.0.0) | Intel NUC 預留分支 | 目前是佔位文件，尚無可部署系統。 |

## 文件導覽

| 想了解 | 文件 |
|---|---|
| 從新裝置安裝、啟動、停止和分層驗收 | [第三方部署手冊](docs/THIRD_PARTY_DEPLOYMENT.md) |
| 兩台電腦完整部署順序、ROS 設定及模型雜湊 | [雙機 Quick Start](docs/QUICK_START_DUAL_DEVICE.md) |
| ROS 2、語音、區網 HTTPS、Android Auto DHU | [T35 部署手冊](docs/DEPLOYMENT.md) |
| 語音操作、KWS、ASR 和確認流程 | [語音導覽](docs/VOICE_NAVIGATION.md) · [KWS 參數](docs/KWS_PARAMETERS.md) |
| 動態導航路段交接 | [導航邏輯](docs/NAVIGATION_LOGIC.md) |
| 區網服務與資安設定 | [Edge Security](docs/EDGE_SECURITY.md) |
| 已發布 v0.1.0 的測試與數據 | [修正與驗證紀錄](docs/RELEASE_0.1.0.md) |
| 本 README 的編排原則與自查表 | [README 編排準則](docs/README_GUIDELINES.md) |

## 維護、授權與求助

此 repo 目前尚未提供 `LICENSE` 檔，程式碼的重用授權尚未明確；如需重用或散布，請先聯絡 repo 維護者確認。部署疑問可先參考上方文件；若要回報問題，請附設備型號、Ubuntu/ROS 版本、使用的 Release/tag、錯誤訊息及可重現步驟，並移除模型、憑證、Token 和個人資料。

維護者：[Jimmy0108](https://github.com/Jimmy0108)。
