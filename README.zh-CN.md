# Reasoning Workflow

[English](README.md) · [下载 Runtime](dist/reasoning-workflow-runtime-3.3.0.zip) · [下载完整 Portable](dist/reasoning-workflow-3.3.0.zip) · [校验和](dist/SHA256SUMS) · [3.3.0 更新说明](skills/reasoning-workflow/docs/RELEASE_3.3.0.zh-CN.md)

**哪条证据会改变答案？** 这套 [Agent Skill](https://agentskills.io/specification) 帮助 AI 判断下一步该核实什么、怎样比较不同解释，以及如何验收交付物。简单问题，一句话就能答完。

<a id="deep-research"></a>
<a id="try-it"></a>

## 试一个问题

> 调用我的 workflow skills。结账页改版前，进入结账页的 1,000 人中有 60 人至少遇到过一次支付失败；改版后，400 人中有 30 人遇到过。改版有用吗？三行说清楚。

对这个虚构案例，一个合格的回答是：

> 遇到支付失败的人数减半，但占结账用户的比例从 6% 升至 7.5%，上升 1.5 个百分点。
>
> 只凭这组前后对比，无法判断变化是不是改版造成的。
>
> 先核对统计口径和客群是否变化；若有同期随机分组的数据，再比较新旧页面。

人数与比例回答的是两个问题。算对比例，也还没回答因果问题。如果用户只问两个比例，算完就可以停。

<a id="edition"></a>

## 选哪个版本？

| 你需要什么 | 建议 |
| --- | --- |
| 日常使用，一个入口 | **[Runtime 精简运行包](dist/reasoning-workflow-runtime-3.3.0.zip)**。保留入口、方法指南、数据规范、可选工具、许可证和校验和，去掉开发测试材料。 |
| 查源码、跑测试、完整交接 | **[Portable 完整包](dist/reasoning-workflow-3.3.0.zip)**。运行指引相同，另附版本记录、测试和评估材料。[规范源目录](skills/reasoning-workflow/) |
| 宿主能自行挑选不同专长 | **[Modular 分体版](modular/README.zh-CN.md)**。从六个专项 Skill 中选择，不含完整的 Portable 路由和共享状态机制。 |
| 使用 DeepSeek Harness 原生插件 | 查看[插件指南](docs/DEEPSEEK_HARNESS.zh-CN.md)。这是独立集成，其他版本不依赖它。 |

Runtime 与 Portable 都叫 `reasoning-workflow`，只启用一份。Modular 中的 `deep-research` 与 [Gemini DemoLab 的同名 Skill](https://github.com/google-gemini/demolab/blob/482f4ef68d6faf4daca4443aca7a63d073f8f21d/skills/deep-research/SKILL.md) 可能冲突。两个项目一起用时，可以保留其中一个 `deep-research`，或使用本项目的 `reasoning-workflow` 入口。以实际加载路径为准。

<a id="install-portable-zh"></a>

## 安装 Runtime 或 Portable

1. 从可信的仓库版本下载一个 ZIP，对照同一版本的[校验和](dist/SHA256SUMS)核对 SHA-256。先解压到宿主不会扫描的位置，启用前检查指引和可选脚本。
2. 将解压后的 **整个 `reasoning-workflow/` 文件夹** 放入宿主支持的目录。以项目级安装为例，入口路径可以是 `.agents/skills/reasoning-workflow/SKILL.md`。注意不要多套一层目录。同一共享目录可能被多个应用读取。
3. 已有同名版本时，先停下，不要直接覆盖。把旧版和自定义改动备份到扫描范围外，再整体替换、重新加载。回滚时恢复完整旧目录。原有 v1 证据包仍可使用；路由索引改变后，重新生成保存过的资源选择。[升级说明](skills/reasoning-workflow/UPGRADE.md)
4. 在新会话中核对选中的路径和版本。先用宿主的显式调用方式试上面的例子，再分别试一个自然提问和一次简单改写。仅凭答案看起来不错，不能证明调用了哪份 Skill。

| 宿主 | 项目级目录 | 如何检查 |
| --- | --- | --- |
| [Codex CLI 或 IDE](https://developers.openai.com/codex/skills/) | `.agents/skills/` | 打开 `/skills`，选择 `$reasoning-workflow` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` | 本地 Skill 可用 `/reasoning-workflow` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `.agents/skills/` 或 `.gemini/skills/` | 查看 `/skills list` |
| [Google Antigravity](https://antigravity.google/docs/skills/) | `.agents/skills/` | [远程个人 Skill 上传](https://antigravity.google/docs/remote-agents/)有 100 个文件、2 MiB 的限制，请使用解压后的 Runtime 文件夹。 |

其他宿主、共享路径、纯聊天环境及排错方法见[宿主指南](skills/reasoning-workflow/references/harness-profiles.md)。本地安装不会自动同步到远程对话。是否发现并加载 Skill 由宿主决定。安装本身不会开通账号、启用工具、切换模型或授予权限。

## 它怎样判断下一步？

- **守住原始需求。** 先弄清什么算完成、哪些内容不能变。能查到的事实自己查，只有会改变结果、又确实需要用户决定的选择才值得问。
- **找到关键未知。** 现实问题要找能区分不同解释的观察；工程问题要检查真实项目和技术约束。如果两者有关，把发现的需求转成可验收的条件。
- **核对推断是否成立。** 读原始材料，核对定义、版本、日期和分母。同一份报告的多次转载仍是一条证据。没查到记录，不等于确认数量为零。
- **知道何时停。** 再查一条证据，能否改变结论或适用范围？回答“是否达标”可能不必查清每个个案；但要交一份完整名单，仍须核对覆盖范围。若前提被纠正，重新检查依赖它的结论。
- **按要求交付。** 验收实际行为或成品，而不只看计划。清楚说明哪些是观察到的，哪些仍不确定。

工作流可在 **Light、Standard、Deep、Max、Ultra** 五档之间选择，用户明确指定的深度优先。**Ultra** 会进一步检验问题本身是否问对了，不要求固定搜索次数、固定人数或长篇报告。没有并行工具，可以依次检验替代解释；没有来源访问权限，就要保留这项限制。

[入口指引](skills/reasoning-workflow/SKILL.md) · [深度调研方法](skills/reasoning-workflow/references/deep-research-loop.md) · [证据何时足够](skills/reasoning-workflow/references/research-closure.md) · [模型与宿主适配](skills/reasoning-workflow/references/model-adaptation.md)

[推导实例](docs/RESEARCH_CASES.md) · [一手来源与设计取舍](docs/RESEARCH_SOURCES.md) · [迁移评估工具包](evals/transfer/README.md) · [小样本同题对照](evals/pilot-3.3.0/README.md)

## 给维护者

阅读指引不需要 Python。可选的 [v2 调研核验工具](skills/reasoning-workflow/references/research-packet-v2.md) 能检查本地来源快照、引文和声明的关联关系。它不能判断引文是否足以推出结论、来源是否真实，或两条观察是否真正独立。

在已具备[测试依赖](skills/reasoning-workflow/scripts/requirements.txt)的源码仓库根目录执行：

```sh
python -m unittest discover -s tests -v
python -B -m unittest discover -s evals/transfer -v
python skills/reasoning-workflow/tests/run_all.py
python scripts/build_runtime_bundle.py --check
python skills/reasoning-workflow/tests/check_package.py --archive dist/reasoning-workflow-3.3.0.zip
```

重新构建时，先生成 Runtime，再生成 Portable，后者会把两个包都写进发行校验清单。打包测试不能衡量研究质量。要评估改进，请在相同条件下做有无 Skill 的对照，单独记录是否真的触发，再对照原始证据评阅答案。[评估指南](https://agentskills.io/skill-creation/evaluating-skills)

[贡献指南](CONTRIBUTING.md) · [隐私说明](PRIVACY.md) · [使用条款](TERMS.md) · [MIT 许可证](LICENSE)
