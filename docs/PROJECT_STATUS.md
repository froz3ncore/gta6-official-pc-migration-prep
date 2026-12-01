# 项目状态与交接

更新时间：2026-12-02 01:10 UTC+8

## 项目目标

为未来 Rockstar 官方 Epic / Steam PC 版的 GTA VI 存档迁移保存可靠证据、验证格式并建立可复现流程。

本项目当前不是转换器，不生成 VIctory / Whiplash 槽位，也不修改游戏 live 存档。只有取得官方 PC 原生存档并确认容器、加密、绑定和 JSAV schema 后，才进入转换实现阶段。

## 当前状态

| 项目 | 状态 |
|---|---|
| Xbox 云存档拉取 | 已完成，支持全量导出与 IPv4 兼容路径 |
| Xbox ASAV v2 容器校验 | 已完成，Save Game Header 与 Data 匹配 |
| 1.0.2.1 解密 | 已完成，HMAC 与密钥流对照向量通过 |
| JSAV v3 解析 | 已完成，Save Garage 与 ViceHex 双解析器一致 |
| 平台无关证据包 | 已生成并校验 |
| GitHub 私有仓库 | 已建立并推送 |
| 官方 PC 样本 | 尚未获取 |
| 官方 PC 转换器 | 尚未实现，等待真实格式样本 |

## 已验证的存档基线

- 手动通关档：`SARC0009`，2026-12-01 22:16:33 UTC+8。
- 自动档：`SARC0015`，2026-12-01 22:19:21 UTC+8。
- 剧情：100%。
- 探索 / 无子类总进度：62.234871。
- BuckMe：1,105,147。
- 储蓄：2,000,000。
- 手动档现金：0。
- 最新自动档现金：12（2026-12-01 22:29:14 UTC+8 备份）。
- JSAV：v3，82 个区块。
- 22:19 版本手动档与自动档：17 个区块不同，65 个相同；ScriptLaw 区块一致。

以上为私人存档摘要，仓库不包含对应存档正文。

## 证据包

当前平台无关准备包位于仓库外：

```text
G:\xboxdev\xbox-cloud-save-downloader\official_pc_prep_20261201_2300\
G:\xboxdev\xbox-cloud-save-downloader\official_pc_prep_20261201_2300.zip
```

包含：

- 28 个原始云端 atom 与完整下午快照。
- 当前故事档、Player 与 Settings 的 Data/Header。
- 与容器核对一致的解密 JSAV。
- 双解析器报告、SHA-256、UTC/CST 时间和版本信息。
- 官方 PC 采集与比对清单。

旧 WGS 树因可能包含过期 atom 未打入准备包；当前故事档以 `latest/` 为准。

## 工具链

| 工具 | 用途 |
|---|---|
| `ardax12/xbox-cloud-save-downloader` | Xbox Connected Storage 云端拉取 |
| `NotHGM/save-garage` | ASAV 校验与 JSAV 解析 |
| `spk-c/ViceHex` | 第二解析器与区块比较 |
| OpenRage 1.0.2.1 参考实现 | 密钥流、HMAC 与存档结构参考 |
| 本仓库 `gta6_prep` | 清单、校验、打包与平台间清单比较 |

外部工具的代码没有合并进本仓库；许可证边界见 [TOOLS.md](TOOLS.md)。

## 备份策略

每次重新拉取云端存档时：

1. 使用新的时间戳目录，不覆盖旧备份。
2. 保留原始 atom、blob manifest 和 reconstructed 容器。
3. 记录云端 `clientFileTime`、etag 和文件大小。
4. 对本地文件生成 SHA-256 并验证完整性。
5. 如只拉取部分槽位，明确记录覆盖范围。
6. 不把 session/token、游戏 executable 或 RPF 放入证据包。

## 官方 PC 上线后的步骤

1. 用同一玩家账号在官方 PC 新建真实存档。
2. 至少保存一次手动档和一次自动档。
3. 导出 Player、Settings 和故事槽容器。
4. 比较外层布局、ASAV/JSAV 版本、加密/HMAC、账号/设备绑定和区块 schema。
5. 在副本上做重封装与解密/解析往返验证。
6. 最后在官方 PC 游戏内验证剧情、金钱和自动档续玩。

完整清单见 [OFFICIAL_PC_CHECKLIST.md](OFFICIAL_PC_CHECKLIST.md)。

## 安全边界

- 不上传私人存档正文、token、session 或游戏资产。
- 不在聊天或仓库中记录设备码登录缓存内容。
- 不在没有官方 PC 样本时声称 Xbox 存档可直接导入 Epic/Steam 版。
- 不通过修改统计块制造通关状态。

## 最近备份

- 备份时间：2026-12-02 01:10 UTC+8。
- 目录：`G:\xboxdev\xbox-cloud-save-downloader\saves_output\backup_20261202_0110\`。
- 标题目录：`Grand Theft Auto VI__2035456122\`。
- 规模：14 个 blob、28 个原始 atom、28 个 reconstructed 文件、14 个 WGS container。
- 原始 atom 大小/HASH：28/28 通过。
- reconstructed 与原始 atom 逐字节一致：28/28 通过。
- SHA-256 清单：备份根目录 `SHA256SUMS.txt`，共 117 条。
- 云端更新：Player 22:29:14、SARC0015 22:29:14、Settings 22:27:53；SARC0009 头时钟仍为 22:16:33，且本地内容与上一份一致。
- 最新自动档解密校验：JSAV v3、82 区块、剧情 100、探索 62.234871、BuckMe 1,105,147、储蓄 2,000,000、现金 12。
