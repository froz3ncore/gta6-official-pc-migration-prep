# GTA VI 官方 PC 迁移准备仓库

目标：为 **Rockstar 官方 Epic / Steam PC 版** 的 GTA VI 存档迁移保留证据、验证材料并建立可复现的比对流程。

**这不是存档转换器，也不是 VIctory / Whiplash 工具。** 当前阶段不修改存档、不生成可导入槽位、不覆盖游戏目录。等官方 PC 发售后，先用真实官方 PC 存档验证格式，再决定是否实现转换。

## 当前能力

- 从 Xbox 云端导出目录生成 SHA-256 文件清单。
- 校验文件是否缺失、增加、修改或违反安全策略。
- 将已验证的证据打包为 ZIP。
- 比较 Xbox 与未来官方 PC 的文件清单。
- 记录游戏版本、导出时间、工具提交、解密校验和解析结果。
- 默认拒绝 token/session、游戏资产和 VIctory/Whiplash 路径进入证据包。

## 快速开始

需要 Python 3.11 或更高版本；核心工具无第三方依赖。

```bash
python -m gta6_prep inventory \
  --root /path/to/xbox-evidence \
  --label xbox-1.0.2.1 \
  --output /path/to/manifests/xbox.json \
  --metadata examples/source-metadata.example.json

python -m gta6_prep verify \
  --manifest /path/to/manifests/xbox.json \
  --root /path/to/xbox-evidence

python -m gta6_prep pack \
  --manifest /path/to/manifests/xbox.json \
  --root /path/to/xbox-evidence \
  --output /path/to/xbox-evidence.zip
```

将清单、校验报告和 ZIP 输出到证据目录（`--root`）之外。ZIP 根部的 `manifest.json` 由工具生成，源证据中的同名文件可保留在其原有子目录。打包会核对 ZIP 内实际文件的大小和 SHA-256，校验通过后才发布到最终路径。在 POSIX 系统上，ZIP 的输出文件系统需支持硬链接。

安装后也可以使用 `gta6-prep` 命令：

```bash
pip install -e .
```

## 官方 PC 样本到位后

```bash
python -m gta6_prep inventory \
  --root /path/to/official-pc-evidence \
  --label official-pc-<store>-<build> \
  --output /path/to/manifests/official-pc.json

python -m gta6_prep compare \
  --xbox /path/to/manifests/xbox.json \
  --pc /path/to/manifests/official-pc.json \
  --output /path/to/reports/manifest-comparison.json
```

清单比较只能说明文件和哈希的结构差异，不能证明存档语义兼容。格式分析按以下顺序进行：

1. 外层容器和文件布局。
2. ASAV/JSAV 版本与头字段。
3. 加密、HMAC、密钥派生。
4. 账号、设备、标题和 SCID 绑定。
5. JSAV 区块 ID 与 schema。
6. 手动档、自动档和档案容器的往返验证。

详见 [官方 PC 比对清单](docs/OFFICIAL_PC_CHECKLIST.md)。

## 仓库结构

```text
gta6_prep/            清单、校验、打包、比较 CLI
tests/                无私人数据的单元测试
examples/             元数据示例
docs/
  ARCHITECTURE.md     仓库边界和数据流
  XBOX_FORMAT.md      当前已验证的 Xbox 格式事实
  OFFICIAL_PC_CHECKLIST.md
  RESEARCH.md         GitHub 工具调研结论
  TOOLS.md            外部工具与许可证边界
```

## 数据安全

- 私人存档、`session.json`、token、游戏 executable/RPF 不得提交。
- `.gitignore` 已覆盖常见证据目录与敏感文件，但不要只依赖它；提交前仍需检查。
- 证据包默认排除 `.git`、VIctory/Whiplash 路径、token/credentials、`.env`、私钥和游戏资产。
- 当前用户的原始证据保存在仓库外的 `G:\xboxdev\xbox-cloud-save-downloader\official_pc_prep_20261201_2300/`，不复制进本仓库。

## 已知事实

当前 Xbox 1.0.2.1 通关档已确认：

- 手动档 `SARC0009`：2026-12-01 22:16:33 UTC+8。
- 旧自动档 `SARC0015`：2026-12-01 22:19:21 UTC+8（存档头）。
- 最新自动档 `SARC0015`：2026-12-01 22:29:14 UTC+8（云端文件时间）。
- 剧情 100%，探索 62.234871。
- BuckMe 1,105,147，储蓄 2,000,000。
- 手动档和旧自动档现金为 0，最新自动档现金为 12。
- JSAV v3，82 个区块；双解析器结果一致。

这些是私人存档摘要，仅用于说明当前准备状态；仓库不包含对应存档正文。
