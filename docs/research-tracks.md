# 七个可选挑战 / Seven optional challenges

这些编号仅标记示例任务，不是领域代码。可跳过所有挑战，在[首页](../README.md)自定方向。Challenge IDs are optional. You can start your own project.

先看[已有任务](https://github.com/166502636-cell/genesis-open-world/issues)，再选一项。点击编号会打开预填标题的提案，提交前可编辑。请写明你选的小问题、方法和预计交付物。可多人独立复核同一问题。认领仅表示意向，不独占方向。

Search existing issues first. Click a track ID to draft a proposal. State one question, method and deliverable. Independent replications and negative results are welcome. Claims are non-exclusive.

| 方向 / Track | 第一项挑战 / First test | 交付与审查 / Evidence |
|---|---|---|
| [A01](https://github.com/166502636-cell/genesis-open-world/issues/new?template=physics.md&title=%5BPhysics%5D%20%5B06%5D%20%5BA01%5D%20) 跨平台复现 / Reproduction | 在新平台运行原版 outer/check.py，比较连续运行和断点恢复。Compare restart vs uninterrupted runs. | 提交版本、平台、误差或脱敏失败日志。Report platform, revision and discrepancies. |
| [B01](https://github.com/166502636-cell/genesis-open-world/issues/new?template=physics.md&title=%5BPhysics%5D%20%5B01%5D%20%5BB01%5D%20) 热传递 / Heat | 用独立双热容解析解核对热流方向及温差衰减。Check a two-capacity analytic solution. | 给出解析曲线、时间步收敛和两侧能量差。Include convergence and energy balance. |
| [C01](https://github.com/166502636-cell/genesis-open-world/issues/new?template=physics.md&title=%5BPhysics%5D%20%5B03%5D%20%5BC01%5D%20) 水汽边界 / Vapour | 等温饱和、欠饱和、过饱和条件下分别检查净通量。Check equilibrium, evaporation and condensation. | 报告水量与潜热收支、通量符号和单位。Account for mass and latent heat. |
| [D01](https://github.com/166502636-cell/genesis-open-world/issues/new?template=physics.md&title=%5BPhysics%5D%20%5B03%5D%20%5BD01%5D%20) 多尺度输运 / Transport | 两域目前只交换热。独立实现惰性示踪剂扩散小算例，保留断开对照。Prototype passive diffusion with a disconnected control. | 核对总量、非负性和网格收敛。Check conservation, positivity and refinement. |
| [E01](https://github.com/166502636-cell/genesis-open-world/issues/new?template=physics.md&title=%5BPhysics%5D%20%5B06%5D%20%5BE01%5D%20) 现实验证 / Measurements | 找到边界和材料可比的公开水温时间序列，先划分校准和盲测段。Find comparable open measurements and reserve a holdout. | 提供来源、许可、测量不确定度、盲测误差与不匹配项。Document licence, uncertainty, errors and mismatches. |
| [F01](https://github.com/166502636-cell/genesis-open-world/issues/new?template=physics.md&title=%5BPhysics%5D%20%5B05%5D%20%5BF01%5D%20) 算力优化 / Performance | 同机同输入定位最耗时的算子，优化一项。Profile and optimize one operator. | 记录多次计时、峰值内存、逐场误差和原检查结果。Report repeated timings, memory, field errors and unchanged checks. |
| [G01](https://github.com/166502636-cell/genesis-open-world/issues/new?template=physics.md&title=%5BPhysics%5D%20%5B04%5D%20%5BG01%5D%20) 自主维持判别 / Passive controls | 用纯扩散反例检验“扰动后恢复”的判据。Test a recovery metric on passive diffusion. | 先写判据，再交完整轨迹、误判率与适用限制。Predeclare the metric and report traces, false positives and limits. |

## 如何交付 / Handoff

- 原版复现用 [Reproduction 表单](https://github.com/166502636-cell/genesis-open-world/issues/new?template=reproduce.md)，保留标题前缀，在其后加方向编号。按 [收件规则](intake.md) 提交完整报告。Use the unchanged benchmark and keep the title prefix.
- 新实验用独立的 [Physics 提案](https://github.com/166502636-cell/genesis-open-world/issues/new?template=physics.md)，标题示例为 `[Physics] [01] [B01] [Result] Two-capacity test`。在正文引用认领单，附版本、输入、命令、基线、结果、局限和可公开的证据。Put evidence in the issue body, not only in comments.
- 代码用 Pull Request，标题带方向编号，正文关联结果单和测试。Link the result issue and tests in your PR. Do not change the reference thresholds to make a test pass.
- 维护者按“已收到 → 可复现 → 独立复核 → 采纳或保留反例”记录判断。方向编号用于搜索，未自动派单。代码合并与正式世界升级分别审批。Track IDs are search tags. A merge does not update the private world.
