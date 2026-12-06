# 参与研究 / Contributing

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
