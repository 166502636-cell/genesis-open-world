# 参与研究 / Contributing

欢迎从一个问题、一条反例或一次复现开始。提出新物理能力或申请升级时，请对照[世界模型标准](docs/world-standard.md)标明证据等级和适用条件。See the [world model standard](docs/world-standard.md) before claiming validation.

## 领域 → 自定方向 → 具体项目 / Field → Direction → Project

1. 在[首页](README.md)选 00–06。标题用方括号标明领域，可组合，如 `[Physics] [01] [06] 接触热流的独立验证`。未标领域默认归入 00。复现报告保留最前面的 `[Reproduction]`，代码 PR 同样可带领域编号。
2. 在正文单独一行写 `Direction: 热接触` 或 `方向：热接触`。自由命名，建议 80 字以内。已有方向可沿用原名，找不到就创建一个。每个 Issue 或 PR 是一条记录，相互引用编号即可协作。请勿只写在评论中。
3. 首次同步即按名称建立临时索引，同名方向下有多位作者时提示维护者复核。关闭的研究保留历史，修改标题或正文会更新分类。合并近义方向、增设领域由社区提议、维护者决定。分类不代表结果获认可。
4. 查看 [Research inbox](https://github.com/166502636-cell/genesis-open-world/actions/workflows/inbox.yml) 最近成功运行的摘要。也可在 GitHub Issues 搜索方向名称，包含已关闭项目。

Choose one or more bracketed field IDs in the title. No code defaults to 00. Put a single line such as `Direction: Heat contact` in the body, then describe your project. Reuse an existing name or invent one. Link related issues and PRs. The inbox groups submissions by name and field. Classification is independent of scientific review. Propose new fields under 00.

## 提交证据 / Submit evidence

1. 在 Issues 中说明准备复核的现象或计算。Search existing issues before starting.
2. 复现者请用原始版本运行 outer/check.py，附运行版本、平台和 checks.json 内容。失败时附最短复现命令和去除个人路径的错误。Report failed runs as well as successful ones.
3. 改代码请创建分支，保留基线，通过 Pull Request 提交方程依据、单位、边界、预期、误差、成本和适用范围。For changes include a control case and a reproducible test.
4. 维护者先核对输入、独立复跑和检查假设。新增结果先进入候选分支，基线变更需要独立复核及回滚试验。Each release should preserve reference inputs and a rollback path.

## 志愿算力 / Volunteer computing

当前为人工领取、独立运行、主动提交的方式。每台机器在自己的副本中工作。仅上传结果摘要和可公开的实验信息。请勿上传密钥、个人文件或来历不明的二进制存档。请勿把个人电脑注册为接收公共 PR 的自动运行器。

Run reviewed code locally and submit only the results you choose to share. Include the commit SHA, input SHA-256, environment, command and full measured residuals. Do not attach private paths, credentials or untrusted snapshots.

## 证据 / Evidence

同一机器重启一致性与跨平台数值一致性分开报告。收支闭合无法单独证明材料参数或边界符合实测。注明数据来源、许可证、改动与不确定性。重复运行同一个输入请标作复现，保留所有失败记录。

Document provenance and redistribution rights for new data. Distinguish numerical verification from experimental validation. Credit contributors by their chosen public names.
