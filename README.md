# LIMO Orin NX｜T35 的文字規劃端

在 T35 輸入「我要先去藥局，再去檢驗中心」後，NX 用本機模型整理站點順序，再透過 ROS 2 回傳給座艙。這個分支保存 NX 上實際使用的整合程式與建置方式。

[下載 NX v0.1.0](https://github.com/Jimmy0108/Deployment_on_edge_device/releases/tag/limo-orin_nx-v0.1.0) · [Jazzy 部署與驗證](orin-nx/README.md) · [雙機 Quick Start](https://github.com/Jimmy0108/Deployment_on_edge_device/blob/main/docs/QUICK_START_DUAL_DEVICE.md) · [回 repo 總覽](https://github.com/Jimmy0108/Deployment_on_edge_device/tree/main#readme)

## NX 整理內容

| 內容 | 結果 |
|---|---|
| 上線套件 | `ornith_nav_ros2` 的節點、提示詞、終端機客戶端、選用 TCP／UDP 橋接和 ROS 2 封裝。 |
| 連線驗證 | Orin NX 上以 Jazzy 建置成功。T35 實測回覆順序為 **藥局 → 檢驗中心**，本機 HTTP API 往返 **665.2 ms**，其中 ROS 2 往返 **662.8 ms**。 |
| 研究資料 | 與 `LLM_speed-up` 比對了 1,586 筆候選檔案。值得保留的補檔包括 E4B 原始結果與摘要、`P1_none_test.json`、Ornith v6 ROS 2 整合紀錄與兩份 LoRA 資料集。從 NX 另存的 546 份實驗檔留在 T35 本機歸檔。 [研究 repo](https://github.com/Jimmy0108/LLM_speed-up) |

## 從 GitHub Release 開始

在 [NX v0.1.0 Release](https://github.com/Jimmy0108/Deployment_on_edge_device/releases/tag/limo-orin_nx-v0.1.0) 的 **Assets** 下載 `limo-orin_nx-v0.1.0.tar.gz` 和 `SHA256SUMS`。這個壓縮檔內含 NX 的 ROS 2 原始碼與部署手冊。模型、llama.cpp 執行檔及 ROS 2 Jazzy 需由部署機準備。

```bash
sha256sum -c SHA256SUMS
tar -xzf limo-orin_nx-v0.1.0.tar.gz
cd limo-orin_nx-v0.1.0/ros2_ws
source /opt/ros/jazzy/setup.bash
colcon build --packages-select ornith_nav_ros2
source install/setup.bash
ros2 run ornith_nav_ros2 nav_node
```

啟動前先準備可在 `127.0.0.1:8080` 提供 `POST /completion` 的本機模型服務。T35 維持預設 `ornith` 協定，兩端須能透過 ROS 2 DDS 互相發現。 [完整部署步驟、topic 與參數](orin-nx/README.md)

## 維護這個分支

從 Git 分支開發時，工作區位於 `orin-nx/ros2_ws`。發行時先更新 ROS 套件版本，再從本分支已驗證的提交推送 `limo-orin_nx-v*` 標籤。GitHub Actions 會從標籤封裝 NX 目錄，檢查版本與 Python 語法，並發布含 SHA-256 的壓縮檔。 [發行流程](.github/workflows/release-orin-nx.yml)
