# 朱利安宪制与治权法（2026）

[![朱利安宪制与治权法（2026）：君主 Julian、首相 Claude、白厅文官 Codex、忠诚反对党 Gemini 的分工图](social.png)](https://jinming4869.github.io/julian-constitution/)

*Julian Constitutional and Governance Act 2026 · 2026 c. 1 (JCGA 2026)*

> 这是一个人做研究时，让三个 AI 分工协作的制度与配套脚本。借用英国君主立宪的职位名称来划分权责，与任何真实政府或机构无关。

**[阅读宪法全文（网页）→](https://jinming4869.github.io/julian-constitution/)**

在 GitHub 上直接点开 `index.html` 只会看到源码，请用上面的网页链接。网页是公开颁布版：正文、三个附表、修订注记、判例册、公报和解释性说明齐全，内部工具路径和私人偏好已删节。

## 为什么要立宪

这套制度要回答三层问题，一层接一层：

1. **能力：哪一个单独用都不够顺手。** Claude 容易漏细节，GPT 难交流，Gemini 会有幻觉。既然各有长短，就扬长避短，让它们构成一个组织。
2. **工程组织：复制粘贴撑不起协作。** 如果只是把内容在几个 AI 之间复制来复制去，既麻烦又容易出错，流程难追溯，版本难管理。分工需要固定的渠道、留痕和版本规则。
3. **委托代理：人和 AI 该是什么政体。** 人作为决策者，既不能被 AI 牵着走，要管得住；又要让 AI 有足够的事权，把派出去的任务真正办完。

答案是照英国君主立宪的格局分工：人保留少数事项的拍板权，其余事权交给内阁。

| 职位 | 由谁担任 | 干什么 |
|---|---|---|
| 君主 | Julian（人） | 定研究问题和方向，在少数保留事项上拍板，其余不管 |
| 首相 | Claude（Claude Code） | 唯一对结果负责：听懂君主、出方案、写执行令、验收、汇报 |
| 白厅常任文官 | Codex（GPT） | 严谨执行和审计：数据处理、估计、构建、独立复算 |
| 忠诚反对党 | Gemini（Antigravity） | 独立出备选方案、挑盲区，可以直接和君主辩论，但不掌行政权 |

被纠正过的错，不靠记性，写成自动检查拦住，这就是本制度的“判例法”。白厅的每一步工作都留在 Codex 软件侧边栏的“白厅”分组里，君主随时可看，这是《过程透明修正法（2026）》的规定。

## 一件大事怎么走完

1. 君主提出问题。
2. 首相摸底，自己出方案；同时在 Antigravity 开一场质询，只给反对党君主的原话和事实，不给自己的方案。
3. 君主去和反对党讨论；讨论完，反对党写一份五行的《修正案摘要》。
4. 首相读回摘要，逐条核实，合成一份交君主拍板。
5. 首相写书面执行令，白厅执行；首相复跑、对数。
6. 成稿文字由首相和反对党各写一版，首相取舍；头条数字交白厅审计复算；定稿。

## 仓库里有什么

```text
index.html                     宪法公开颁布版
roles/auditor.md               白厅审计员的角色说明
tools/codex-worker             首相向白厅派活、派审计、追加指令、查看结果
tools/patch-codex-subagent.py  给 codex-subagent 打三处补丁（会话标题、侧边栏分组、隔离个人记忆）
tools/agy-ask                  首相通过本机 Antigravity 向反对党开质询、读回回复和修正案摘要
tools/constitution-check       核对三份规程的总纲逐字相同、三家的全局规则入口链接正确
```

三份规程的原文（给 Claude Code、Codex、Antigravity 各一份）不在仓库里。想照搬这套制度，可以按网页上的总纲和附表自己写。

## 派工工具：codex-subagent

白厅的派工建立在 [hachiwii/codex-subagent](https://github.com/hachiwii/codex-subagent) 之上。它让 Claude Code 像调用自己的子代理一样调用 Codex，支持后台运行、追加指令和完成通知。该项目没有声明开源许可，所以本仓库不转载它的代码，只提供补丁脚本：

```bash
git clone https://github.com/hachiwii/codex-subagent ~/.claude/skills/codex-subagent
python3 tools/patch-codex-subagent.py
mkdir -p ~/.claude/codex-agents && cp roles/auditor.md ~/.claude/codex-agents/
```

补丁适配上游 2026-11-22 的版本。它只在 `codex-worker` 设置的环境变量下生效，不设置时与原版行为相同：

- `CS_THREAD_NAME`：会话在 Codex 软件里的标题，如“白厅｜事由”
- `CS_THREAD_SECTION`：归入 Codex 侧边栏的分组，如“白厅”
- `CS_THREAD_MEMORY=disabled`：白厅既不读也不写使用者的 Codex 个人记忆

## 常用命令

```bash
# 派活（必须写 --title 事由，它会成为 Codex 软件里的会话标题）
codex-worker --title "重算主样本回归" /path/to/project "执行令正文"
codex-worker --audit --title "复算表 2 的头条数字" /path/to/project "审计范围"
codex-worker --resume <名字> "追加指令"
codex-worker --list | --log <名字> | --result <名字> | --stop <名字>

# 质询反对党
agy-ask open --title "研究设计质询" /path/to/project "事实底稿和要回答的问题"
agy-ask wait <会话ID>        # 等它答完，并核对实际答话的模型
agy-ask read [--all] <会话ID>
agy-ask summary <会话ID>     # 君主还没在 Antigravity 里发言时会拒绝

# 核对宪法
constitution-check           # 加 --hook 可接入 Claude Code 的编辑后钩子
```

## 环境与注意事项

- 在 macOS 上使用和测试。需要 Claude Code、Codex（命令行版，或 ChatGPT 桌面版自带的 Codex）、Antigravity 桌面版，以及 Node.js 和 Python 3。
- **权限**：`codex-worker` 让 Codex 以完全权限运行（`bypassPermissions`），审计模式也一样，“只读”只靠角色说明约束。只在你信任的项目目录里用，或自行收紧。
- **依赖内部接口**：补丁用到 Codex 的实验接口（侧边栏分组、按会话关闭记忆）；`agy-ask` 通过 Antigravity 本机的内部接口工作，Antigravity 必须开着。两者都可能随软件更新失效。
- **模型名**：默认模型写在 `tools/codex-worker` 顶部和 `roles/auditor.md` 里；`agy-ask` 默认用 Gemini 4 Neon，可用环境变量 `AGY_MODEL` 改。

## 许可

- `tools/` 和 `roles/` 里的代码：[MIT](LICENSE)
- 宪法文本（`index.html`、本说明）：[CC BY 4.0](LICENSE-TEXT)，转载改编请注明出处
- codex-subagent 的版权归其作者所有，不在本仓库许可范围内
