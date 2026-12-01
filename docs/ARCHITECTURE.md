# 架构与边界

## 目标

把“Xbox 云存档拉取 → 解密 → 解析 → 校验 → 官方 PC 样本比对”的准备工作变成可复现流程，而不是在官方 PC 格式未知时猜测转换方式。

## 数据流

```text
Xbox Connected Storage
        |
        v
原始 atom / blob manifest
        |
        v
reconstructed Save Game Data + Save Game Header
        |
        +--> 1.0.2.1 解密 --> JSAV v3 --> 双解析器校验
        |
        v
平台无关证据目录 --> inventory / verify / pack
                                 |
                                 v
                    官方 PC 样本到位后的清单比较与格式分析
```

## 本仓库负责

- 证据清单和 SHA-256 校验。
- 安全打包策略。
- 格式事实、工具版本和已知风险记录。
- 官方 PC 样本采集与比对清单。
- 未来转换器的测试基架。

## 本仓库不负责

- 不实现云端认证，不保存 token/session。
- 不包含游戏 executable、RPF 或私人存档正文。
- 不生成 VIctory / Whiplash 槽位。
- 不在没有官方 PC 样本时声称 Xbox 存档可直接导入 Epic/Steam 版。
- 不自动修改统计、金钱、任务或脚本区块。

## 为什么清单比较不等于兼容

相同文件名和哈希只能证明二进制一致；不同哈希也可能只是时间戳、压缩或账号绑定不同。真正的兼容性还需要验证外层容器、加密/HMAC、JSAV 版本、区块 schema 和游戏内读档行为。

## 安全策略

`gta6_prep.core.Policy` 默认：

- 拒绝符号链接。
- 跳过 `.git`、VIctory/Whiplash、tokens、credentials 目录。
- 拒绝 session/token、`.env`、私钥、exe/dll/rpf 等文件。
- 单文件默认上限 256 MiB。
- ZIP 只包含 manifest 中已验证的文件。

策略是防止误提交，不是加密或脱敏。私人证据仍应保存在受控目录。
