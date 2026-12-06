# LIMO Orin NX｜T35 的文字規劃端

在 T35 輸入「我要先去藥局，再去檢驗中心」後，T35 的 Humble 節點把原句送到 NX。NX 上的 Jazzy 節點向本機模型請求地點順序，T35 收到「藥局 → 檢驗中心」後顯示待確認路線。

```text
T35 瀏覽器 → T35 Python HTTP → /ornith/nav/request
    → NX ornith_nav_ros2/nav_node → 本機 llama-server /completion
    ← /ornith/nav/response ← JSON：input、request_id、success、places、truncated
```

## 在 NX 部署

先從 [GitHub Release](https://github.com/Jimmy0108/Deployment_on_edge_device/releases/tag/limo-orin_nx-v0.1.0) 取得 NX 專用壓縮檔及 SHA256SUMS。請執行 `sha256sum -c SHA256SUMS` 後再解壓，進入解壓目錄下的 `ros2_ws`。若從 Git 分支建置，工作區位於 `orin-nx/ros2_ws`。

已驗證裝置為 Jetson Orin NX aarch64、Ubuntu 24.04.5、Python 3.12、ROS 2 Jazzy。先準備能提供 llama.cpp `POST /completion` 串流回覆的本機模型服務。現場運行的是 Gemma 4 12B 導航 LoRA v7 Q4_K_M，搭配 Gemma 4 12B INT4 的 MTP draft。模型權重和 llama.cpp 編譯產物由部署機提供。若只有 T35 需要 ROS 2，模型 HTTP 的監聽位址可用 `127.0.0.1:8080`。 [模型實驗與調參](https://github.com/Jimmy0108/LLM_speed-up/tree/main/06_Gemma4%E6%A5%B5%E8%87%B4%E5%8C%96_20261127)

```bash
source /opt/ros/jazzy/setup.bash
colcon build --packages-select ornith_nav_ros2
source install/setup.bash
ros2 run ornith_nav_ros2 nav_node
```

在另一個終端機載入相同的環境後，可先用 `ros2 run ornith_nav_ros2 nav_client "我要先去藥局，再去檢驗中心"` 檢查地點。T35 使用預設模式 `--ros-protocol ornith`。雙方的 ROS domain 及 DDS 網路需要可互相發現。NX 的 JSON 請求欄位是 `query`、回覆欄位是 `places`。T35 的另一個 `correlated` 模式送的是 `text`、讀的是 `stops`，連此 NX 時請選 `ornith`。

## 程式怎麼接

| 入口 | 作用 |
|---|---|
| [nav_node.py](ros2_ws/src/ornith_nav_ros2/ornith_nav_ros2/nav_node.py) | `_on_request` 接收 `std_msgs/msg/String`，`_extract` 呼叫 llama.cpp、組合站點及延遲，再回應 ROS 2。 |
| [prompts.py](ros2_ws/src/ornith_nav_ros2/ornith_nav_ros2/prompts.py) | 建立各語言提示詞與 few-shot 樣本，處理串流和逗號分隔的地點。 |
| [nav_client.py](ros2_ws/src/ornith_nav_ros2/ornith_nav_ros2/nav_client.py) | NX 診斷用終端機，透過 request ID 關聯回覆，可讀取 `/ornith/nav/chunk`。 |
| [nav_bridge.py](ros2_ws/src/ornith_nav_ros2/ornith_nav_ros2/nav_bridge.py) | 提供另一個 TCP/UDP 入口，透過 nav_client 轉成 ROS 2。T35 預設直接使用 DDS topic。 |
| [ROS 套件目錄](ros2_ws/src/ornith_nav_ros2) | `setup.py`、`setup.cfg`、ament 資源及 `package.xml` 登錄執行入口，也保留原套件的選用 GUI。 |

現場用 `ros2 run … nav_node` 單獨啟動。若改用套件原有的 launch，會同時啟用 GUI，並把 `max_tokens` 從 192 改成 48。觀察到的可選 TCP 橋接監聽所有介面，且沒有身分驗證和每個 TCP 連線的行長上限。若只接 T35，可只啟動 `nav_node`。TCP 橋接跨信任區部署前需另行處理存取控制和輸入界限。

## 驗證

- NX 的 Jazzy 重新建置封裝，在獨立 ROS domain 及本機模型替身上驗證純文字與帶 ID 的 `query`。兩種請求都回傳兩站，指定 ID 原樣回傳。
- T35 現行 HTTP API 透過真實 NX 無快取取得 HTTP 200，回覆依序為「藥局、檢驗中心」。本次 API 往返 **665.2 ms**，其中 ROS 2 往返 **662.8 ms**。這是一筆驗證樣本。
- 此分支保存運行版 ROS 套件的原始碼與可重建結構。[T35 使用手冊](https://github.com/Jimmy0108/Deployment_on_edge_device/tree/main#readme) · [原套件終端說明](ros2_ws/src/ornith_nav_ros2/TERMINAL.md)
