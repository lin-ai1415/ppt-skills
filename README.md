# PPT Skills 合集

面向 Codex、Claude Code 与兼容 Agent Skills 的演示文稿资源库。仓库提供一个可直接调用的综合技能，以及可追溯到具体版本的上游技能目录。

当前版本包含 147 项 PPT 相关技能，来自 102 个上游仓库，附 22 份带许可证的入口原文。

## 安装综合技能

在目标项目中运行以下命令，安装 `ppt-workbench`。

```bash
npx skills add lin-ai1415/ppt-skills --skill ppt-workbench -a codex
```

将 `codex` 换成 `claude-code` 可安装到 Claude Code。也可以从 [GitHub Releases](https://github.com/lin-ai1415/ppt-skills/releases/latest) 下载 ZIP，把解压后的完整 `ppt-workbench/` 目录放进项目的 `.agents/skills/`（Codex）或 `.claude/skills/`（Claude Code）。命令行选项见 [Skills CLI 文档](https://github.com/vercel-labs/skills/blob/main/docs/commands.md)。

在对话中可直接说：

- 用 `ppt-workbench` 把这份中文论文做成 12 页可编辑答辩 PPT，沿用我给的学校模板，引用保留页码。
- 用 `ppt-workbench` 更新原 PPTX 的三张数据图，保留母版、演讲稿和既有动画。
- 用 `ppt-workbench` 把技术分享做成 Slidev，同时导出脱机 PDF。

## 验收工具

- [PPTX 结构检查](skills/ppt-workbench/scripts/check_pptx.py) 可核验幻灯片顺序、隐藏页、内部引用和预期页数，并与原稿比较 ZIP 部件。通过 `--protect` 可将母版、备注等约定必须保持原样的部件设为自动检查项。
- [PDF 逐页对比](skills/ppt-workbench/scripts/compare_pdfs.py) 可检查同一渲染器导出的两份 PDF，按页排除计划内的改动。此工具需要 PyMuPDF。

命令和适用范围见 [可编辑交付与验收](skills/ppt-workbench/references/delivery.md)。

## 文件夹

- [skills/ppt-workbench](skills/ppt-workbench/SKILL.md) 是综合 Skill，包含 PowerPoint、浏览器／Markdown、学术、视觉及质检流程。
- [collection/CATALOG.md](collection/CATALOG.md) 是按用途组织的上游技能清单，包含固定提交链接和再分发状态。
- [collection/catalog.json](collection/catalog.json) 是同一目录的机器可读版本。
- [collection/snapshots](collection/snapshots/README.md) 存放有明确再分发许可的部分上游 `SKILL.md` 原文和许可证。所需脚本、素材和运行环境可按目录链接从上游获取。

合集基于 2026-12-04 可访问的公开来源。搜索范围见 [收录方法](collection/README.md)。合集中原创内容使用 [MIT 许可证](LICENSE)，上游原文适用随附的原许可证。

## 维护验证

`python scripts/catalog.py --online` 可重新下载并核对全部固定版本的入口文件散列。运行 `python -m unittest discover -s tests -v` 可执行验收工具的回归测试。PDF 测试在安装 PyMuPDF 后运行。
