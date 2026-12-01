# GitHub 调研记录

检索时间：2026-12-01。目标是找到“Xbox GTA VI 存档 → Rockstar 官方 Epic/Steam PC 版”的同方向仓库。

## 结论

未发现完全同目标的公开仓库。现有项目主要解决存档编辑、Xbox 云存档拉取或 VIctory/Whiplash 兼容层转换，不能当作官方 PC 移植方案。

## 相关项目

| 仓库 | 能力 | 与官方 PC 目标的关系 |
|---|---|---|
| `ardax12/xbox-cloud-save-downloader` | Xbox Connected Storage 云端导出 | 可复用拉取能力 |
| `NotHGM/save-garage` | ASAV/JSAV 解析、编辑、Xbox/VIctory 支持 | 可复用解析和校验；VIctory 导出不使用 |
| `spk-c/ViceHex` | JSAV/ASAV 解析、区块比较、编辑 | 可复用第二解析器和结构比较 |
| `Noamb15/gta6-ps5-to-victory` | PS5 → VIctory 转换 | 目标不是官方 PC |
| `LilBigJP/ztrx-ps5-save-import` | PS5 解密档导入 ztrx | 目标不是官方 PC |
| `Cuebert/gta6-save-editor` | Xbox 兼容运行时存档编辑 | 目标不是官方 PC |

## 决策

先建立准备仓库，固化证据和比对流程；不提前实现转换器。等官方 PC 样本可获取后，再根据真实格式决定是否扩展为转换仓库。
