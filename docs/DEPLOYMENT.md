# LIMO T35 部署與發行

地圖與模擬導航可先依照 [README 的快速安裝](../README.md#在-ubuntu-跑起來) 啟動。下列步驟適用於接 NX、安裝語音模型、開放區網錄音與自行發行 wheel。

## ROS 2 與 NX

首次同時部署兩端時，請先依照[雙機 Quick Start](QUICK_START_DUAL_DEVICE.md)完成模型、ROS 2 和文字驗收。

Ubuntu 22.04 可搭配 Humble 和系統 Python 3.10，Ubuntu 24.04 可搭配 Jazzy 和系統 Python 3.12。ROS 2 需使用相同 Ubuntu 的系統 Python 並讀取 apt 安裝的 ROS 2 套件。Humble 的部署範例如下。

```bash
source /opt/ros/humble/setup.bash
/usr/bin/python3 -m venv --system-site-packages .venv-limo-ros
.venv-limo-ros/bin/python -m pip install ./limo_t35-0.1.0-py3-none-any.whl
.venv-limo-ros/bin/python -c 'import rclpy; from std_msgs.msg import String'
.venv-limo-ros/bin/limo-t35 --no-browser
```

預設以 `std_msgs/msg/String` 在 `/ornith/nav/request` 發送文字，從 `/ornith/nav/response` 接收含 `places` 的 JSON。和 NX 核對 ROS_DOMAIN_ID、QoS、網路 discovery 和 RMW 實作。已有相同文字的結果時可沿用回覆，介面分別顯示瀏覽器端到端與 ROS 2 往返。對端支援 JSON request ID 時可選 `--ros-protocol correlated`。 [Humble 安裝](https://docs.ros.org/en/humble/Installation.html) · [Jazzy 安裝](https://docs.ros.org/en/jazzy/Installation.html)

## 語音、區網與 DHU

取得相同版本的 repo 以使用 requirements 和安裝腳本。下列步驟將依賴和模型放在 XDG 使用者資料目錄，也可直接把已匯出的 Breeze 模型放到相同位置。

```bash
limo_data_dir="${XDG_DATA_HOME:-$HOME/.local/share}/limo-t35"
mkdir -p "$limo_data_dir"
python3 -m venv "$limo_data_dir/.venv-asr"
"$limo_data_dir/.venv-asr/bin/python" -m pip install -r requirements-asr.txt
bash setup_kws.sh
PYTHONPATH=src "$limo_data_dir/.venv-asr/bin/python" -m limo_t35.export_breeze_asr \
  --output "$limo_data_dir/models/breeze-asr-25-int8"
```

點「啟用『小蔣』喚醒」並授權麥克風。OpenVINO 預設使用 GPU，可指定 `--asr-device CPU`。也可用 `--asr-python`、`--kws-model`、`--asr-model` 指定外部路徑。區網錄音需使用受信任 HTTPS，請依新機器的 IP 配置憑證。DHU 由 Android SDK 安裝，可用 `--android-auto-dhu` 指定。 [語音與區網 HTTPS](VOICE_NAVIGATION.md) · [區網安全](EDGE_SECURITY.md) · [KWS 參數](KWS_PARAMETERS.md) · [DHU 安裝](VOICE_DHU_INSTALL_LOG.md)

## 開發與發行

來源位於 `src/limo_t35`。舊版操作記錄中的 `bash start.sh` 在套件版改用 `limo-t35`。

```bash
python3 -m venv .venv-build
.venv-build/bin/python -m pip install build
.venv-build/bin/python -m build --wheel
```

更新 pyproject.toml 版本後以一致的 `limo-t35-v*` tag 發行。GitHub Actions 從標籤重建 wheel，驗證安裝並上傳 wheel 和 SHA-256 校驗檔。第二個專案預留分支 `limo-nuc-v0.0.0`，各自維護提交與發行標籤。 [修正與驗證](RELEASE_0.1.0.md) · [發行流程](../.github/workflows/release.yml)
