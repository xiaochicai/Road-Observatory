# 来源说明

- YOLO11s 权重：复制自 `D:\BU\601\EC601-Project\models\yolo11s.pt`。
- Ultralytics 与 OC-SORT：复制自既有项目 `.venv/Lib/site-packages/ultralytics`，版本 8.4.176。原项目已集成 `trackers/oc_sort.py`；平台复用同一实现，不声称是新增原创算法。源码保留文件头和许可证；Ultralytics 许可信息：https://www.ultralytics.com/license 。
- MariaDB 11.4.5 Windows ZIP：https://archive.mariadb.org/mariadb-11.4.5/winx64-packages/mariadb-11.4.5-winx64.zip 。便携启动方式依据官方文档：https://mariadb.com/docs/server/server-management/install-and-upgrade-mariadb/installing-mariadb/binary-packages/installing-mariadb-windows-zip-packages 。原始发行目录内保留许可证。
- UAVDT 数据：仅从既有 `D:\BU\601\Datasets` 读取抽样，原数据未改动，未将完整数据集复制进平台。来源和使用限制沿用数据集原有说明。
- Flask、Waitress、PyMySQL、imageio-ffmpeg 等依赖版本见 requirements.lock.txt，许可见各包发行元数据。

本项目交付为本机课程/演示用途。以上许可文件应随相关源码或二进制一起保留。
