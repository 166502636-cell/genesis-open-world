# Genesis Open World

**如果我们只给定物理规律、初始条件和环境边界，一个世界能自己演化出什么？**

Genesis 是一项开放的长期研究计划。我们的目标是构建一个完整的数字物理世界，逐步把人类已知的物理科学纳入同一套可计算、可检验、可修正的世界模型。从引力与时空、量子现象与电磁相互作用，到材料、化学反应、流体与气候，每种理论都要说明自己在什么条件下有效，以及怎样和其他理论共同描述同一个世界。

我们最终想追问，物质在持续交换能量的环境中，能否自发形成有边界、能维持自身的结构，甚至出现生命？这个问题仍然开放。即使没有出现预期现象，只要能找出哪条假设错了，世界模型就能向前走一步。

**What can a world become if we specify only physical laws, initial conditions and boundaries?**

Genesis is an open research effort to build a unified digital world encompassing known physics. We want theories from quantum physics to gravitation, materials and climate to interact within their tested domains. Our long-term question is whether self-maintaining structures and eventually life could arise without scripted outcomes. That question remains open.

## 第一次来？带着一个问题就能加入 / Start here

**只用手机和一个 AI 也能参与。** 不必先读懂代码。复制下面这段话给你常用的 AI，把最后一句换成自己的观察。

```text
我想参与 Genesis 开放研究。请用日常语言帮我把一个疑问变成可检查的问题。
项目 https://github.com/166502636-cell/genesis-open-world
先读 docs/start.md 和 docs/capabilities.md。读不到就告诉我，请我粘贴相关内容。
先问我一个问题，等我回答后，分开写项目已有证据、我的猜想、怎样检查、什么结果会推翻猜想。
最后给我一条简短的 [Idea] 标题和可粘贴的正文。不要虚构实验、引用或查重结果，不要替我发布。
我的观察或兴趣是……
```

1. [看一个完整例子，或复制离线资料](docs/start.md) · [看看世界目前能做什么](docs/capabilities.md)
2. [查有没有人提过](https://github.com/166502636-cell/genesis-open-world/issues?q=is%3Aissue) → [提交一个想法](https://github.com/166502636-cell/genesis-open-world/issues/new?template=idea.md)。登录 GitHub，检查内容后再公开。无需下载、写代码或提供 API 密钥。
3. 想亲自试一次？[在自己的 GitHub 副本运行实验](docs/run.md) · [给编程助手的指令](docs/start.md#coding)

**English** · [Copy an AI prompt or see a worked example](docs/start.md#english) · [Explore evidence](docs/capabilities.md) · [Share an idea](https://github.com/166502636-cell/genesis-open-world/issues/new?template=idea.md) · [Run in the cloud](docs/run.md)

## 这个世界的标准 / World standards

以现实中可以测量的结果检验模型。每一项物理能力都要回答四个问题。

| 问题 / Question | 验收依据 / Evidence |
|---|---|
| **依据是什么？** What governs it? | 给出方程、单位、适用条件和来源。区分实测、文献、拟合与假设。Document laws, units, domains and parameter provenance. |
| **如何与世界相连？** How does it interact? | 说明系统边界和交换量。跨域传递要在双方账目中对应，报告守恒残差。Specify fluxes and reconcile both sides of each interface. |
| **现实能否推翻它？** What could falsify it? | 预先确定容差，用独立对照和未参与拟合的实测数据检验预测。Declare tolerances and test held-out observations. |
| **别人能否复核？** Can others reproduce it? | 提供版本、输入、运行命令、误差、成本和失败记录。Publish reproducible inputs, costs, errors and failures. |

物理规律决定演化。AI 可以学习物理关系、估计误差和加速计算。禁止把生存目标、指定行为或自动修复写进模型，再将结果称为自然涌现。

AI may learn physical relations, estimate errors and accelerate computation. Scripted survival, behaviour or repair cannot count as evidence of emergence.

[完整标准与验收流程 / Standards and evidence levels](docs/world-standard.md) · [发起研究 / Start a project](https://github.com/166502636-cell/genesis-open-world/issues/new/choose)

**当前进度**　公开代码已提供热传递、浮力流和水汽交换的数值实验。不同区域目前只通过热量耦合。完整物理覆盖、长期自主维持和生命涌现均未实现。

**Current status**　The public benchmark models heat transfer, buoyancy and vapour exchange. Its two domains exchange heat only. Full physics coverage, autonomous maintenance and emergent life remain research goals.

## 你想研究什么？ / Choose a field

你可以完善这个世界，也可以提出证据推翻现有假设。点击下方领域，自己命名研究方向，再用一个具体问题作标题。没有合适分类就选 00。下表描述的是开放研究范围，当前代码只实现了其中一部分。

Pick a field to start an issue. Name your own direction and ask a specific question. Add more codes for interdisciplinary work. These are open fields, not claims about implemented physics.

| 研究入口 / Start a proposal | 可以从这里出发 |
|---|---|
| [00 自由探索 / Open exploration](https://github.com/166502636-cell/genesis-open-world/issues/new?template=physics.md&title=%5BPhysics%5D%20%5B00%5D%20) | 提出全新领域，或质疑模型的基本假设 |
| [01 基础物理 / Fundamental physics](https://github.com/166502636-cell/genesis-open-world/issues/new?template=physics.md&title=%5BPhysics%5D%20%5B01%5D%20) | 研究支配演化的规律与适用尺度 |
| [02 物质与化学 / Matter & chemistry](https://github.com/166502636-cell/genesis-open-world/issues/new?template=physics.md&title=%5BPhysics%5D%20%5B02%5D%20) | 研究物质的性质、结构与变化 |
| [03 环境与空间 / Environment & space](https://github.com/166502636-cell/genesis-open-world/issues/new?template=physics.md&title=%5BPhysics%5D%20%5B03%5D%20) | 研究外界条件与系统之间的相互作用 |
| [04 复杂系统与生命起源 / Complex systems & origins of life](https://github.com/166502636-cell/genesis-open-world/issues/new?template=physics.md&title=%5BPhysics%5D%20%5B04%5D%20) | 研究自组织、信息和自主维持的判据 |
| [05 计算科学与人工智能 / Scientific computing & AI](https://github.com/166502636-cell/genesis-open-world/issues/new?template=physics.md&title=%5BPhysics%5D%20%5B05%5D%20) | 改进计算方法，让 AI 学习物理规律 |
| [06 观测与科学验证 / Observation & validation](https://github.com/166502636-cell/genesis-open-world/issues/new?template=physics.md&title=%5BPhysics%5D%20%5B06%5D%20) | 用实测、独立复现和反例检验模型 |

例如 / Example — `[Physics] [01] [06] 热流方向能否用独立解验证？`，正文填写 `Direction: 热接触`。

[浏览已有研究 / Browse issues](https://github.com/166502636-cell/genesis-open-world/issues?q=is%3Aissue) · [分类规则 / How to contribute](CONTRIBUTING.md) · [七个可选挑战 / Optional challenges](docs/research-tracks.md)

## 首个公开验证案例 / First public benchmark

热量从水域传入微腔时，一侧失去的能量是否等于另一侧得到的能量？如果中途保存再恢复计算，结果还一样吗？这个案例用两个可以独立检查的问题，检验未来各个物理模块都需要遵守的接口规则。

Does energy leaving one domain enter the other? Does restarting change the trajectory? This experiment tests both properties at a shared thermal interface.

![热交换基准模拟曲线 / Reference simulation](docs/reference.png)

### 五分钟上手 / Quick start

在仓库根目录使用 64 位 Python 3.10，建议创建独立虚拟环境。Use Python 3.10 in a clean environment. On Windows run the following in PowerShell.

~~~powershell
py -3.10 -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
.venv/Scripts/python.exe outer/check.py
~~~

Linux / macOS

~~~sh
python3.10 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python outer/check.py
~~~

成功时程序以 0 退出。打开 outer/trial.png 看曲线，将 outer/checks.json 与 [Windows 参考结果](docs/reference.json) 比较。运行中断或结果不同也欢迎提 Issue。通过检查后可以用同一环境运行 python outer/bath.py --steps 10，独立候选档 outer/candidate.npz 会保留进度。

A successful run exits with code 0. Compare outer/checks.json with the reference and open a reproduction issue. The benchmark writes local outputs only. You decide what to submit.

### 结果能说明什么？ / What does a pass mean?

基准从 v10 快照第 810 步出发，运行 40 步，在第 16 步保存并恢复，另做降温凝结和断开热接触两个对照。通过检查说明该版本在指定工况下满足[数值门槛](outer/check.py)。材料参数与真实边界仍需独立实测验证。[几何、参数与近似](docs/physics-zh.md)

The test compares uninterrupted and restarted trajectories and includes condensation and disconnected controls. Passing verifies numerical checks for this case. Physical calibration and long-term stability remain open.

## 研究成果回流 / Research inbox

从 Git 克隆的干净副本运行 `python research.py submit`。它会执行物理基准、核对输出，生成本地 .research/submission.md。请检查内容，自行复制到 GitHub 的 Reproduction Issue。研究提案用 Physics 模板，代码变更提交 PR。只下载 ZIP 的读者也可运行 outer/check.py 并手动报告。

From a clean Git checkout run `python research.py submit`. Review and paste .research/submission.md into a Reproduction issue. No automatic upload. See [维护与复核操作](docs/intake.md).
## 选一个任务加入 / Join the first replication challenge

| 你能投入的时间 | 第一个任务 | 如何获得反馈 |
|---|---|---|
| 5 分钟 | [检查一个模型假设](https://github.com/166502636-cell/genesis-open-world/issues/new?template=physics.md)，附上公开依据 | 在原帖讨论可验证的改动 |
| 15 分钟 | 跑一次基准，提交 [复现记录或失败日志](https://github.com/166502636-cell/genesis-open-world/issues/new?template=reproduce.md) | 在 Actions 收件箱查看初筛 |
| 一个周末 | 用另一种方法检验热流符号、步长收敛或量纲 | 关联 Issue 和 PR，记录独立复核结果 |

## 贡献与署名 / Credit

提出理论、提供数据、复现实验、发现错误和提交代码都值得记录。即使结果推翻了我们的预测，也请保留证据。

公开 Issue 和 PR 会显示提交账号。研究收件箱按同步时读取的 GitHub 用户名和原帖编号记录贡献。可在模板中填写希望在阶段致谢中使用的名字、共同贡献者及分工，或选择不列名。致谢由维护者核对，选择不列名不会隐藏 GitHub 公开记录。

Public issues and PRs identify the submitting account. The inbox records the GitHub username and source number. For release acknowledgements, optionally list preferred names, roles and consenting collaborators, or opt out. This does not hide public GitHub activity.

[参与说明 / Contributing](CONTRIBUTING.md) · [研究收件箱 / Research inbox](https://github.com/166502636-cell/genesis-open-world/actions/workflows/inbox.yml)

## License

Original project code and simulation snapshot are distributed under [Apache-2.0](LICENSE). Third-party dependencies retain their own licenses. [CoolProp](https://coolprop.org/) supplies fluid properties. The numerical scenario uses assumed boundary parameters.
