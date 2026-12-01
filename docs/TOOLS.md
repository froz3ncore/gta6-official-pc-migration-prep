# 外部工具与许可证边界

本仓库的核心 Python 工具为原创实现，不复制以下项目代码。外部工具应作为可选适配器安装或克隆在证据目录之外。

| 工具 | 用途 | 许可证 | 固定提交/版本 |
|---|---|---|---|
| `ardax12/xbox-cloud-save-downloader` | 云端拉取 | MIT | v0.1.0 |
| `NotHGM/save-garage` | Xbox ASAV 校验、JSAV 解析 | GPL-3.0，含 NOTICE 附加条款 | `23e0d5159c810598eee459657c445e93b0c7563a` |
| `spk-c/ViceHex` | 第二解析器、区块比较 | GPL-3.0 | `d122c85844764ba5f3dc2895e74489691af6c92a` |
| OpenRage | GTA VI 存档加密/统计参考 | 参考源码副本 | 1.0.2.1 对应实现 |

如果未来把 GPL 工具代码合并进本仓库，需要重新评估整个仓库的许可证和分发义务。当前仅记录接口、命令和提交，不 vendoring 代码。
