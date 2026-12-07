# T35 與 Orin NX 雙機 Quick Start

以已發行的 v0.1.0 為準。A 是操作座艙，B 是文字規劃端。先在 B 啟動模型和 ROS 2 節點，確認 B 能回覆地點，再到 A 驗證網頁。若只想看地圖和流程，可先在 A 單獨啟動座艙。 [T35 快速安裝](../README.md#在-ubuntu-跑起來)

第一次部署、需要停止服務或逐層診斷時，請參考[第三方部署、啟動與驗收手冊](THIRD_PARTY_DEPLOYMENT.md)。

| 裝置 | 已實測環境 | 下載 |
| --- | --- | --- |
| A · ADLINK T35 | Ubuntu 22.04 · x86-64 · Python 3.10 · ROS 2 Humble | [T35 wheel 與 SHA256SUMS](https://github.com/Jimmy0108/Deployment_on_edge_device/releases/tag/limo-t35-v0.1.0) |
| B · Jetson Orin NX | Ubuntu 24.04 · aarch64 · Python 3.12 · ROS 2 Jazzy | [NX 原始碼壓縮檔與 SHA256SUMS](https://github.com/Jimmy0108/Deployment_on_edge_device/releases/tag/limo-orin_nx-v0.1.0) |

先在 A 安裝 `python3-venv` 與 Humble，在 B 安裝 Jazzy 和 `python3-colcon-common-extensions`。把兩台接到同一個可做 DDS discovery 的區網。下列例子使用 domain `88`，兩台可以一起改成場域指定的值。A、B 的下載檔和校驗檔請各自存放。 [Humble 安裝](https://docs.ros.org/en/humble/Installation/Ubuntu-Install-Debs.html) · [Jazzy 安裝](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html)

## 1. B 啟動模型服務

NX Release 內含 ROS 2 套件。要重現原版的導航輸出，請向模型持有人取得下列兩個 GGUF，並準備支援 MTP 的 `llama-server`。目前尚未確認有可提供兩個相符權重的公開下載來源，已查到的公開同名 Draft 雜湊也不同。只有 Release 檔案時，可以完成後面的 `colcon build`，完整文字規劃要等模型服務可用。 [推論環境與原研究紀錄](https://github.com/Jimmy0108/LLM_speed-up/tree/main/06_Gemma4%E6%A5%B5%E8%87%B4%E5%8C%96_20261127)

| 現場檔案 | SHA-256 |
| --- | --- |
| `gemma-4-12b-nav-lora-v7-Q4_K_M.gguf` | `8f7fc713a779d1d666be13e0ceef6d969e83cc902acdace6a70de459f136ac0e` |
| `mtp-gemma-4-12B-it-Q4_0.gguf` | `fcb35dea42c71333db904cee11baac525c9ef872818ee3753f6cb156f3c6f4f6` |

接收檔案後用 `sha256sum <檔名>` 核對。現行 NX 實測的 llama.cpp 提交為 `2d8a32502909ca065c41c4cf5f2fb1c427c047fc`，CUDA 架構為 SM87。下列命令使用該版本的現場推論參數，先把前面三個路徑換成自己的位置。 [llama.cpp 固定提交](https://github.com/ggml-org/llama.cpp/commit/2d8a32502909ca065c41c4cf5f2fb1c427c047fc)

```bash
LLAMA_BIN="/path/to/llama-server"
MODEL_PATH="/path/to/gemma-4-12b-nav-lora-v7-Q4_K_M.gguf"
DRAFT_PATH="/path/to/mtp-gemma-4-12B-it-Q4_0.gguf"
"$LLAMA_BIN" -m "$MODEL_PATH" -md "$DRAFT_PATH" \
  --spec-type draft-mtp --spec-draft-n-max 5 --spec-draft-n-ubatch 64 \
  -ngl 99 -fa on -c 2048 -b 1024 -ub 256 -t 4 -ctk q8_0 -ctv q8_0 \
  -np 1 --swa-full --reasoning off --host 127.0.0.1 --port 8080
```

保留模型終端機。在 B 的另一個終端機檢查 `POST /completion`。收到 HTTP 200 與推論回覆後再繼續。

```bash
curl --fail-with-body --max-time 30 http://127.0.0.1:8080/completion \
  -H 'Content-Type: application/json' \
  -d '{"prompt":"你好","n_predict":8,"stream":false}'
```

## 2. B 建置 ROS 2 套件並先做本機驗證

在 B 把壓縮檔和 `SHA256SUMS` 放在一起，執行：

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

看到 `nav node ready` 後保持節點運行。另開終端機，進入同一個 `ros2_ws`，載入相同的 Jazzy、ROS 設定與 `install/setup.bash`，再執行：

```bash
ros2 run ornith_nav_ros2 nav_client "我要先去藥局，再去檢驗中心"
```

預期順序是 **藥局 → 檢驗中心**。這一步成功代表 B 的 ROS 節點已能和本機模型協作。 [NX 套件與參數說明](https://github.com/Jimmy0108/Deployment_on_edge_device/blob/limo-orin_nx-v0.1.0/orin-nx/README.md)

## 3. A 安裝 wheel 並啟動座艙

在 A 的下載目錄驗證 T35 wheel，建立可讀取系統 ROS 2 套件的虛擬環境。NX v0.1.0 使用 `ornith` 協定。

```bash
sha256sum -c SHA256SUMS
source /opt/ros/humble/setup.bash
export ROS_DOMAIN_ID=88
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
export ROS_LOCALHOST_ONLY=0

python3 -m venv --system-site-packages .venv-limo
.venv-limo/bin/python -m pip install --no-index ./limo_t35-0.1.0-py3-none-any.whl
.venv-limo/bin/limo-t35 --check
.venv-limo/bin/limo-t35 --no-browser --ros-protocol ornith
```

## 4. 從 A 驗收雙機流程

1. 在 A 開啟 `http://127.0.0.1:8765/`，點 **文字規劃**。
2. 輸入「我要先去藥局，再去檢驗中心」，取消勾選 **同一句文字沿用上次回覆**，再按 **送出規劃**。
3. 核對順序 **藥局 → 檢驗中心**，畫面應顯示站點及 ROS 2 往返耗時。按 **確認並開始導航** 後，才會在 A 的地圖上開始模擬。
4. 文字確認後，再測 A 的手動錄音或「小蔣」喚醒。 [KWS、Breeze ASR 與 HTTPS 配置](DEPLOYMENT.md#語音區網與-dhu)

| 卡在哪一步 | 先檢查什麼 |
| --- | --- |
| B 的 HTTP 推論失敗 | 檢查 B 的模型程序、權重及 8080 埠，等模型載入後重試。 |
| B 的 `nav_client` 沒有站點 | 看 `nav_node` 和模型日誌，確認兩者使用同一個 `127.0.0.1:8080`。 |
| B 單機成功，A 找不到對端 | 在兩台載入各自 ROS 環境及相同 domain/RMW 後，執行 `ros2 topic info -v /ornith/nav/request` 及 `ros2 topic info -v /ornith/nav/response`，檢查對端的訂閱與發布端點。再核對 ROS discovery、區網防火牆與網卡。 |
| A 可打字，但錄音失敗 | 先在 A 的本機頁面確認麥克風、ASR 模型和 GPU。若使用其他區網裝置，確認瀏覽器信任 HTTPS 憑證。 |

驗收範圍為雙機文字規劃與瀏覽器導航模擬。 [v0.1.0 雙機量測與計時邊界](RELEASE_0.1.0.md#nx-實機文字規劃)
