# LIMO Orin NX v0.1.0

T35 的 ROS 2 文字規劃端，包含 `ornith_nav_ros2`、套件建置檔案與部署手冊。已在 Orin NX 的 ROS 2 Jazzy 重建，並以 T35 實際確認兩個導航站點的回傳順序。

- `limo-orin_nx-v0.1.0.tar.gz` 為 NX 專用原始碼封裝。解壓後從 `ros2_ws` 使用 `colcon build --packages-select ornith_nav_ros2`。
- `SHA256SUMS` 用於驗證下載的壓縮檔。
- 模型權重與 llama.cpp 由部署機準備。 [部署手冊](https://github.com/Jimmy0108/Deployment_on_edge_device/blob/limo-orin_nx-v0.1.0/orin-nx/README.md)
