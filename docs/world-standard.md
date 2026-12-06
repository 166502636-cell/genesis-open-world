# Genesis 世界模型标准 / World model standard · v1

**世界的范围由要解释的现象决定。可信程度由独立证据决定。** 这份标准约束物理能力声明及正式版本升级。任何人都可以先提出一个问题或反例，不必在投稿前完成全部验证。

This standard governs scientific claims and promotion to the reference world. A question, failed test or counterexample is welcome at any stage.

## 01 统一描述 / Shared description

- 每个模块声明状态变量、单位、坐标系、参考系、时间基准、初始条件、边界条件和外部源。接口使用 SI 单位或明确可复算的换算。
- 记录方程、物性出处、适用区间、不确定度和忽略项。每个关键参数标明实测、文献、拟合或假设。超出适用范围时标记结果，不能默认为有效预测。
- 两套理论覆盖同一现象时，给出采用条件、重叠区对照和切换误差。允许有效理论与近似，必须解释舍弃了哪些自由度及其影响。

Declare states, units, frames, clocks, sources, initial and boundary conditions. Give equations, provenance, uncertainty and validity limits. Test overlapping models and quantify approximation and transition errors.

## 02 相互作用 / Coupling

- 对适用的能量、质量、动量、电荷等收支，列出储量变化、边界通量和源汇。开放系统必须把与外界的交换计入。涉及反应或质量能量转换时，按适用理论选择守恒量。
- 每次跨域交换声明方向、时间区间、单位及映射方式。例：无额外储能的接触面，甲域流出 2 J，乙域应流入 2 J。若界面本身储能，应单列其变化。
- 检查断开耦合、平衡极限、时间步和网格变化。报告误差随运行时间的累积。禁止以隐蔽重置、截断或补偿掩盖残差。

Balance storage, fluxes and sources for each applicable conserved quantity. Account for interface storage, test disconnected and equilibrium limits, and report convergence and drift.

## 03 证据等级 / Evidence levels

| 可公开声明 / Claim | 最低证据 / Minimum evidence |
|---|---|
| 已提出 / Proposed | 问题、可被否定的预测和对照设计。A falsifiable prediction and control. |
| 已实现 / Implemented | 可运行版本、输入、输出和已知局限。Runnable revision, inputs, outputs and limits. |
| 数值已验证 / Numerically verified | 在声明工况通过明确的解析解、独立算法或基准对照，记录适用的守恒与收敛检查。Reference tests, numerical budgets and applicable convergence checks. |
| 实测已验证 / Empirically validated | 用未参与拟合的观测检验，报告测量不确定度、偏差、失败区间与适用范围。Held-out observations, uncertainty, bias and failure regions. |
| 独立复核 / Independently checked | 另一个人对指定版本独立核验，附方法和结果。注明复核的是数值还是实测结论。A separate reviewer documents exactly which claim was checked. |

独立复核可以对应不同证据等级。跨机器复现只能支持相应的数值结论。不得把一个案例的验收结果推广到整个世界。

Independent review is a separate attribute. Replication alone cannot establish empirical accuracy or validate unrelated domains.

## 04 验收与升级 / Acceptance and promotion

1. 先写预测量、对照、误差指标、容差依据、失败条件与计算预算。按测量精度和用途分别设定，不设全世界通用的“真实度百分比”。
2. 隔离校准、开发验证与最终测试。冻结模型后再评估留出的数据。若看到测试结果后修改模型，保留原结果，另找独立测试。
3. 保留代码版本、输入摘要、环境、随机种子（如适用）、命令、原始输出、失败记录和成本。AI 近似模型须与独立基准比较，标明训练范围及超出范围时的处理。
4. 正式升级前完成独立复核、现有案例回归、备份及恢复演练，由维护者批准。公共仓库合并、收件箱初筛与正式世界升级分别记录。

Predeclare thresholds and budgets. Separate calibration, development and final tests. Archive failures and reproducibility metadata. Benchmark learned approximations. Require independent review, regression checks, backups, a restore drill and maintainer approval for promotion.

## 05 自然涌现 / Emergence

外部驱动、初始结构和人为控制必须披露。研究自主维持时，先排除被动弛豫、持续外部纠偏和数值伪影。记录系统与环境间的物质和能量交换，比较扰动前后轨迹与独立对照。单次恢复、结构持续存在或程序能长时间运行，都不足以证明生命出现。

Disclose forcing, initialization and controls. Test passive relaxation, external correction and numerical artifacts as alternative explanations. Persistence or a return to baseline alone cannot establish life.

[返回项目 / Project](../README.md) · [提交与复核 / Review](intake.md)
