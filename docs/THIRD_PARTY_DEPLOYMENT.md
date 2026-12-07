# 第三方部署、啟動與驗收手冊

本文件提供第一次接觸專案的人一條可追蹤的部署路徑。它補充已發布的 [T35 安裝步驟](../README.md#在-ubuntu-跑起來) 與 [雙機 Quick Start](QUICK_START_DUAL_DEVICE.md)，並說明每一步的前置條件、預期結果、停止方式和故障定位。

> **驗證範圍：**已知的運行基準是 T35／x86-64、Ubuntu 22.04、Python 3.10、ROS 2 Humble，以及 Orin NX／aarch64、Ubuntu 24.04、Python 3.12、ROS 2 Jazzy。這兩組是本專案的設備紀錄，不代表所有 Ubuntu 版本、DDS 組合或硬體都已驗證。單機地圖是瀏覽器導航模擬；雙機驗收是文字規劃加模擬導航，不是實車安全驗收。

## 部署前先選擇模式

| 模式 | A：T35 | B：Orin NX | 可用範圍 |
|---|---|---|---|
| 單機地圖與模擬 | 安裝 T35 wheel 並啟動座艙 | 不需要 | 地圖、路線預覽和瀏覽器內模擬導航。 |
| 雙機文字規劃 | T35 wheel、ROS 2 Humble、網路/DDS 設定 | NX ROS 2 套件、Jazzy、本機 `llama-server` 及模型 | T35 送出文字、NX 回傳站點順序、使用者確認後進入模擬。 |
| 語音輸入 | T35 語音依賴、KWS/ASR 模型及可用音訊裝置 | 若要 LLM 規劃，仍需雙機模式的 B | 本機或已信任 HTTPS 的瀏覽器錄音、辨識和地點規劃。語音模型不包含在 T35 wheel。 |

## 發行檔與外部依賴

請從各自的 GitHub Release 下載程式套件與 `SHA256SUMS`，不要把 `main` 原始碼版本與其他版本的 Release 混用。

| 項目 | 來源／檢查方式 | 是否包含於 Release |
|---|---|---|
| T35 Python wheel | [T35 v0.1.0](https://github.com/Jimmy0108/Deployment_on_edge_device/releases/tag/limo-t35-v0.1.0)，以 `sha256sum -c SHA256SUMS` 驗證 | 有 |
| NX ROS 2 原始碼封裝 | [Orin NX v0.1.0](https://github.com/Jimmy0108/Deployment_on_edge_device/releases/tag/limo-orin_nx-v0.1.0)，以 `sha256sum -c SHA256SUMS` 驗證 | 有 |
| ROS 2 | Ubuntu 對應的 Humble／Jazzy 官方安裝方式 | 否；需在目標機安裝 |
| NX `llama-server` | 依指定 llama.cpp commit 建置並啟用 Jetson CUDA；完整環境和現場參數見 [雙機 Quick Start](QUICK_START_DUAL_DEVICE.md) | 否 |
| NX 導航 LoRA 與 MTP Draft | 向有權限的模型持有人取得；使用 Quick Start 列出的 SHA-256 核對 | 否；目前未確認可公開取得且雜湊相符的權重 |
| KWS 與 ASR 模型 | 依 [語音部署手冊](DEPLOYMENT.md#語音、區網與-dhu) 下載／匯出到部署使用者的資料目錄 | 否 |
| TLS 私鑰及伺服器憑證 | 依 [區網安全手冊](EDGE_SECURITY.md) 在部署主機建立；不得從其他主機複製私鑰 | 否 |

Release 下載只證明取得了程式套件，**不代表模型、ROS 2、GPU 驅動、DDS 網路或憑證已經安裝及驗證**。請勿把模型、私鑰、麥克風錄音或個人憑據加入 Git。

## A 電腦：安裝及啟動 T35

以下適用於已發布的 T35 wheel。若要 ROS 2 文字規劃，需先安裝 Humble；若只看座艙模擬，則可略過 ROS 2 設定。

1. 安裝系統 Python 3.10 以上及 venv 工具；雙機模式另安裝 Ubuntu 22.04 對應的 ROS 2 Humble。
2. 下載 T35 Release 的 wheel 和校驗檔，放在同一個目錄。
3. 在下載目錄驗證並建立虛擬環境。雙機 ROS 2 模式先載入 Humble，單機模擬則不需要：

```bash
sha256sum -c SHA256SUMS
```

單機地圖模擬建立一般 venv；雙機 ROS 2 模式要使用可讀取系統 ROS 2 Python 套件的 venv：

```bash
# 單機模擬
python3 -m venv .venv-limo

# 雙機 ROS 2：先載入 Humble
source /opt/ros/humble/setup.bash
python3 -m venv --system-site-packages .venv-limo
```

兩種模式接著都安裝同一個 wheel 並做基本檢查：

```bash
.venv-limo/bin/python -m pip install --no-index ./limo_t35-0.1.0-py3-none-any.whl
.venv-limo/bin/limo-t35 --check
```

4. 雙機模式在啟動前設定雙機 Quick Start 所列的 `ROS_DOMAIN_ID`、RMW、localhost 設定；單機模擬不需要這些變數。
5. 啟動命令中的 `--ros-protocol ornith` 只用於雙機模式；單機可以省略：

```bash
# 單機地圖模擬
.venv-limo/bin/limo-t35 --no-browser

# 雙機文字規劃（先 source Humble，並 export Quick Start 中的 ROS 設定）
.venv-limo/bin/limo-t35 --no-browser --ros-protocol ornith
```

6. 開啟 `http://127.0.0.1:8765/`，點地圖房間，確認路線預覽和模擬移動。

前景執行時按 `Ctrl+C` 停止座艙。若使用 HTTPS、區網服務或 systemd，請依 [部署與資安文件](DEPLOYMENT.md) 操作；不要把開發用的本機 HTTP 當成區網 HTTPS。

## B 電腦：建置及啟動 Orin NX

1. 準備已安裝 ROS 2 Jazzy 的 Ubuntu 24.04／aarch64 主機，以及 `python3-colcon-common-extensions`。
2. 準備本機 `llama-server` 和權重。確認模型 SHA-256 與 [雙機 Quick Start](QUICK_START_DUAL_DEVICE.md) 完全相符；模型服務只需提供 NX 本機的 `127.0.0.1:8080/completion`。
3. 下載 NX Release 壓縮檔與校驗檔，然後建置：

```bash
sha256sum -c SHA256SUMS
tar -xzf limo-orin_nx-v0.1.0.tar.gz
cd limo-orin_nx-v0.1.0/ros2_ws
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=88
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
export ROS_AUTOMATIC_DISCOVERY_RANGE=SUBNET
colcon build --packages-select ornith_nav_ros2
source install/setup.bash
ros2 run ornith_nav_ros2 nav_node
```

4. 在另一個終端機載入相同 ROS 2、domain 與 RMW 環境，執行本機 `nav_client`，依 [Quick Start](QUICK_START_DUAL_DEVICE.md) 確認回傳「藥局 → 檢驗中心」。
5. 兩端的本機驗收都通過後，才從 A 啟動座艙並測試 DDS 跨機請求。

模型服務、`nav_node` 和 T35 座艙都是前景程序時，各自在終端按 `Ctrl+C` 停止。先停止 T35 請求端，再停止 NX ROS 節點，最後停止模型服務。使用 systemd 或其他程序管理器時，需以其對應命令停止服務。

## 雙機驗收順序

每一項都應記錄時間、Git tag、作業系統、ROS 發行版與結果。前一步失敗時，不要用後一步的畫面推定前一步正常。

| 順序 | 檢查 | 預期結果 | 失敗時先查 |
|---|---|---|---|
| 1 | A 上執行 `limo-t35 --check` | wheel 資源和基本啟動條件檢查通過 | Python 版本、虛擬環境及 wheel 安裝結果。 |
| 2 | B 的 HTTP completion 測試 | `127.0.0.1:8080/completion` 回 HTTP 200 並有推論內容 | llama-server log、模型/Draft 路徑與 SHA、VRAM/RAM、CUDA 建置。 |
| 3 | B 啟動 `nav_node`，同機呼叫 `nav_client` | 回覆站點陣列且順序符合測試句 | `nav_node` log、模型 API、ROS 環境是否在兩個終端都載入。 |
| 4 | A、B 設定同一 ROS Domain/RMW，互查 topic | `/ornith/nav/request` 有 NX 訂閱端、`/ornith/nav/response` 有 NX 發布端 | 網卡、子網、DDS discovery、多播/防火牆、localhost-only 設定。 |
| 5 | 從 A 網頁送出未快取文字 | 順序與 B 本機測試一致，畫面出現往返時間 | A Python 服務 log、兩個 topic、請求逾時和 NX 推論時間。 |
| 6 | 在 A 確認路線 | 只有使用者確認後才開始瀏覽器導航模擬 | UI 候選路線是否有效、是否有未識別地點或被安全檢查拒絕。 |

## 診斷與安全操作

- **網頁打不開：**確認 T35 程序仍在執行，再於 T35 本機檢查 `curl -I http://127.0.0.1:8765/`；檢查瀏覽器網址和埠是否正確。
- **`--check` 通過但文字規劃不可用：**`--check` 不是 NX／ROS 2 端到端檢查。先確認 T35 啟動時已載入 Humble，再依雙機驗收順序分層排查。
- **ROS topic 看不到對端：**先確認 A、B 的 domain 與 RMW，並確認不是只在 loopback 通訊；之後檢查兩台實際網卡與 DDS discovery。Fast DDS 的跨網段或防火牆設定依現場網路，不應直接套用未驗證的固定埠規則。
- **語音無法啟用：**先用 `http://127.0.0.1:8765/` 驗證本機麥克風權限。其他裝置瀏覽器需使用受信任 HTTPS；另外檢查 ASR/KWS 虛擬環境、模型目錄、Intel GPU 執行環境及 `--asr-device` 設定。
- **瀏覽器收到地點但不開始導航：**這是預期的人機確認步驟。確認地點存在於地圖並按「確認並開始導航」；未知或無法解析的站點應修正輸入，不要略過地圖地點驗證。
- **更新或回復：**記下目前 Release/tag 與 SHA，保留原虛擬環境及設定；新版本請使用新的虛擬環境安裝並驗收。出問題時重新使用原 wheel/tag 和原啟動設定，不要覆寫模型、TLS 私鑰或系統 ROS 安裝。

區網 HTTP 8765 不加密；跨裝置錄音應使用受信任 HTTPS。不要將服務暴露到公網，也不要把 ROS 2 topic 可連通視為已具備身分驗證。完整限制與尚待雙端配置的項目見 [EDGE_SECURITY.md](EDGE_SECURITY.md)。

## 目前無法僅靠公開 Release 完成的步驟

1. 取得 SHA 相符的導航 LoRA 與 MTP Draft：需由有權限的模型持有人提供。
2. 在新 Orin NX 從原始碼重建並驗收指定 llama.cpp CUDA/MTP 執行檔：Release 不含此二進位檔。
3. 在未列出的 Ubuntu 版本、其他 GPU/CPU、其他 DDS 網路及不同麥克風/瀏覽器上驗證相容性。
4. 以真實機器人進行 Nav2、碰撞避免、電梯或功能安全驗收：本 repo 的地圖移動與路線交接是瀏覽器模擬。

若上述任何一項完成，請把設備型號、軟體版本、指令、原始測量檔與失敗案例一起記入對應部署紀錄；沒有實際執行的步驟不可標成已驗收。
