# 用浏览器复现一次 / Run in your browser

需要 GitHub 账号和可使用 GitHub Actions 的权限。计算在你自己的 GitHub 副本上运行，使用该账号的 Actions 资源。请先确认个人或组织的用量设置。无需安装 Python，也不用把密码或令牌交给 AI。

1. 点击 [Fork 创建自己的副本](https://github.com/166502636-cell/genesis-open-world/fork)，确认新仓库左上角是自己的账号。已有副本请先检查版本，避免覆盖自己的修改。
2. 进入副本的 **Actions**。如提示启用工作流，先阅读[运行步骤](../.github/workflows/reproduce.yml)，仅在信任该版本时启用。选 **Reproduce bath**，点 **Run workflow**，选未修改的 main，再确认运行一次。不要在原仓库找运行按钮。
3. 打开这次运行，等到完成。成功后在底部 **Artifacts** 下载 **reproduction**，解压查看 **trial.png**（曲线）、**checks.json**（数值）和 **submission.md**（投稿正文）。图和数值在 outer 子目录中。
4. 打开 [复现投稿](https://github.com/166502636-cell/genesis-open-world/issues/new?template=reproduce.md)。标题保留 `[Reproduction]`，注明 GitHub Actions 和运行编号。在正文粘贴 submission.md 全文，保留 JSON 围栏，并附可公开的运行链接。检查后自己提交。副本不会自动向原项目投稿。
5. **失败也有价值。** 请贴出失败步骤、提交号和脱敏报错。不要使用别人的输出补齐。如果没有运行权限或只想提问，[换用简单投稿](start.md)。

云端复跑使用 GitHub 托管环境。同类运行可能被标为重复，不能充当不同硬件的独立验证。若用自己的电脑，请在干净的 Git 克隆中按[首页](../README.md)创建环境并安装依赖，运行 `python research.py submit`，从 `.research/submission.md` 取结果。

## Ask AI to explain / 让 AI 读结果

```text
我会提供自己运行生成的 checks.json。请用白话解释 restart_equal、final.contact 和 max_abs，保留单位。区分模拟结果与现实测量。没有参考文件不要猜容差。若运行失败，只分析脱敏错误，不生成替代数据。不要改写 submission.md 的 JSON。
```

[Fork](https://github.com/166502636-cell/genesis-open-world/fork) the official repository. In your own copy, review the workflow and usage settings, enable Actions if needed and select Reproduce bath → Run workflow on unchanged main. Download the reproduction artifact. Read outer/trial.png and outer/checks.json. Paste submission.md unchanged into a [reproduction issue](https://github.com/166502636-cell/genesis-open-world/issues/new?template=reproduce.md) with your run URL. Redact errors before sharing. Nothing is automatically submitted upstream.
