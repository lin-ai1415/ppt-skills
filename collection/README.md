# 收录方法

检索于 2026-12-04 进行。来源包括 [GitHub 仓库搜索](https://github.com/search?type=repositories&q=ppt+skill)、[skills.sh](https://skills.sh/) 和网页搜索返回的原作者仓库。检索使用 PPT、PowerPoint、PPTX、slides、presentation、pitch deck、Marp、Slidev、reveal.js、Beamer，以及中文演示文稿、答辩和模板等术语。

- 每条记录指向可读取的上游 `SKILL.md`，核对文件头的技能名和提交。一个仓库可以包含多条独立技能。
- 优先纳入直接产出演示文稿、修改文稿、做视觉重建、转格式、写逐页讲稿或验证演示文稿的工作流。通用绘图、办公和值得参照的工具文档保留在综合技能的相关参考中。
- 同一个仓库的同一技能尽量保留上游主入口。工具同名但各有独立维护者或流程的项目可以并存。
- 许可证列反映 GitHub 仓库元数据、技能自带许可证声明或随附文件。目录链接保留了原始许可信息。只有另行核过再分发条件的入口才保存原文。
- 目录反映这次公开搜索可找到并核验的结果。私有项目、尚未被索引的仓库和未来新增技能不在这一版本的覆盖范围内。入口核验可确认文件存在，本库未安装或运行所有上游工作流。

新增或更新条目时，记录原项目、完整提交 SHA、相对路径、用途及许可证线索，更新 JSON 索引，并用 `python scripts/catalog.py --write` 生成 Markdown。复制原文时保持字节不变并附上适用许可证与原项目标识。可使用 `python scripts/catalog.py` 检查目录一致性。
