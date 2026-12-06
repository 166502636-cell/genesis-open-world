# Genesis Open World

**一台普通电脑能复现这片水域的热量和水量收支吗？** 我们在 1 厘米水域里模拟热传导、微弱浮力流、蒸发和凝结，并通过热接触连接一个独立的 400 微米微腔。第一项公开挑战是让不同机器从同一状态运行，核对热流方向、守恒误差和断点恢复。

**Can you reproduce this coupled bath on your computer?** This CPU benchmark couples a 10 mm bath to a separate 400 µm chamber through heat transfer. The first community task is to independently check flux direction, conservation and restart reproducibility.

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

![Reference simulation](docs/reference.png)

## 五分钟上手 / Quick start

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

## 实验与证据范围 / Scope

基准从 v10 第 810 步开始，运行 40 步，共 24 毫秒模拟时间。第 16 步恢复后重跑余下 24 步，比较同一机器上的状态数组与历史。另跑降温凝结和断开热接触两个对照。参考结果中约 189 nJ 热量流向微腔。跨平台浮点差异应报告，数值门槛见 [check.py](outer/check.py)。

The bath uses 50³ cells at 200 µm, the chamber 40³ at 10 µm. They exchange heat only. The benchmark covers a short numerical trajectory. Physical calibration, long-term stability and autonomous maintenance remain open questions. The chamber starts from a fixed simulated snapshot, with no historical initialization dependency. [模型与假设](docs/physics-zh.md)

## 一起做研究 / Contribute

- **复现实验** 在自己的电脑跑一次，提交机器架构、软件版本、完整误差和异常。优先征集 Linux 和 macOS 的独立结果。
- **独立物理核算** 用解析双热容系统核查接触热流的符号、量纲和收敛性。欢迎用另一门语言实现。
- **算力与性能** 固定输入和输出误差预算，报告耗时、峰值内存与加速前后的状态差异。
- **实测数据** 提交具有明确许可、几何、材料、传感器位置和同步边界记录的公开水相传热数据来源。

[参与说明 / Contribution guide](CONTRIBUTING.md) · [物理假设](docs/physics-zh.md)
## 研究成果回流 / Research inbox

从 Git 克隆的干净副本运行 `python research.py submit`。它会执行物理基准、核对输出，生成本地 .research/submission.md。请检查内容，自行复制到 GitHub 的 Reproduction Issue。研究提案用 Physics 模板，代码变更提交 PR。只下载 ZIP 的读者也可运行 outer/check.py 并手动报告。
 
From a clean Git checkout run `python research.py submit`. Review and paste .research/submission.md into a Reproduction issue. No automatic upload. See [维护与复核操作](docs/intake.md).
## 选一个任务加入 / Join the first replication challenge

| 你能投入的时间 | 第一个任务 | 如何获得反馈 |
|---|---|---|
| 5 分钟 | [检查一个模型假设](https://github.com/166502636-cell/genesis-open-world/issues/new?template=physics.md)，附上公开依据 | 在原帖讨论可验证的改动 |
| 15 分钟 | 跑一次基准，提交 [复现记录或失败日志](https://github.com/166502636-cell/genesis-open-world/issues/new?template=reproduce.md) | 在 Actions 收件箱查看初筛 |
| 一个周末 | 用另一种方法检验热流符号、步长收敛或量纲 | 关联 Issue 和 PR，记录独立复核结果 |

参与者可以在报告末尾注明希望使用的公开署名，或选择匿名。阶段致谢按复现、发现错误、提供数据和方法改进分别记录。可复现的失败同样值得署名。请注明资料来源及授权范围。

Choose a task above. Contributions include failed runs, independent checks and documented corrections. Tell us how you wish to be credited in release notes, or opt out.

## License

Original project code and simulation snapshot are distributed under [Apache-2.0](LICENSE). Third-party dependencies retain their own licenses. [CoolProp](https://coolprop.org/) supplies fluid properties. The numerical scenario uses assumed boundary parameters.
