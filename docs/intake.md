# 如何收到和审查研究成果

## 贡献者

使用 Git 克隆后按 README 安装依赖，运行 python research.py submit。打开 .research/submission.md，检查内容，复制到标题以 [Reproduction] 开头的 Issue 正文。请保留代码围栏。重复提交用编辑正文。报告文件含操作系统类型、架构、软件版本、提交哈希、工况和数值，提交前由本人决定是否公开。

## 维护者

1. 远端启用 Issues 和 GitHub Actions。默认分支上的 Research inbox 工作流随 Issue 和 PR 的建立、编辑、关闭等事件以及每日 01:17 UTC 运行，也可手动运行。Actions 摘要展示中文收件箱，可下载 30 天有效的汇总文件。初筛处理正文，评论和 Discussions 需另外查看。
2. 在仓库根目录运行 python research.py sync。它从 GitHub origin 推断仓库，或使用 python research.py sync --repo OWNER/REPO。公开库可匿名查询，限流时可通过环境变量 GH_TOKEN 提供只读凭据。首次同步后打开 .research/OWNER/REPO/INBOX.md。脚本同步全部开放和已关闭的 Issue 与 PR，每次拉取时看到的原文按摘要归档。未同步期间已删除的修订无法找回。定时任务运行在 GitHub，本地拉取需要执行命令。
3. 对同一 commit 和相同检查数据标记重复，失败、格式异常、超限和偏离参考结果进入人工队列。主要门槛见 research.py 的 LIMITS。末值相对容差 1e-8、绝对容差 1e-15 是初筛设置，不能替代科学判断。提交者可以伪造环境和结果，请独立验证来源。作者与复核者均按公开账号记名。
4. 在隔离机器上审查指定版本代码再复跑，获取另一位复核者生成的 .research/evidence.json。维护者用本地索引 index.json 中的完整 version 登记已人工核实的候选。以下大写参数均需替换。相同报告需要补充独立来源证明，留给人工复核。
   
~~~sh
python research.py sync --repo OWNER/REPO
python review.py OWNER/REPO candidate NUMBER VERSION evidence.json REVIEWER
python review.py OWNER/REPO rollback
~~~

候选与撤销逐条保存在 .research/OWNER/REPO/decisions.json，null 表示撤销最近一条有效记录。独立证据按哈希存于 proofs。原文、证据和审批均在本地，请备份 .research。审批仅用于复现实验记录，不能自动认证复核人身份。正文修订后需重新核对版本，旧审批只对原哈希有效。

## 代码与正式世界

PR 的 Reproduce bath 在 GitHub 托管机器执行，默认只读。收件箱工作流只运行默认分支脚本，读取 PR 元数据。建议为 main 开启分支保护，要求 check 成功及批准，并在新推送后重新审批。合并前使用可信基线脚本复测变更，检查提交是否修改验证代码或降低门槛。带外部代码的 PR 不在个人主机自动执行。

合并只更新公共代码。正式世界独立保管，升级时另需维护者批准、既有存档备份、候选迁移、独立物理验证及恢复演练。本工具的 rollback 仅撤销本地候选登记。公开包不含私人世界写入入口。
