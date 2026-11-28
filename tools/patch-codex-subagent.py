#!/usr/bin/env python3
"""给本机装好的 codex-subagent 打上本宪法需要的三处补丁。

codex-subagent（https://github.com/hachiwii/codex-subagent）没有声明开源许可，本仓库不转载它的代码。
请先自行安装它：
    git clone https://github.com/hachiwii/codex-subagent ~/.claude/skills/codex-subagent
再运行本脚本：
    python3 tools/patch-codex-subagent.py [codex-subagent.mjs 路径]

补丁只在设置了下列环境变量时生效（codex-worker 会自动设置），不设时行为与原版相同：
    CS_THREAD_NAME      会话在 Codex 软件里的标题（如“白厅｜事由”）
    CS_THREAD_SECTION   归入 Codex 侧边栏的分组（如“白厅”）
    CS_THREAD_MEMORY    设为 disabled 时，白厅既不读也不写使用者的 Codex 个人记忆
"""
import os, sys

# 适配上游版本：hachiwii/codex-subagent main@345e337311a6（2026-11-22）。
PATH = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser(
    "~/.claude/skills/codex-subagent/bin/codex-subagent.mjs")

# (原文中的一行锚点, 替换成的内容)。锚点在原版里各出现一次。
PATCHES = [
    (
        '    this.server = new AppServer(a.cwd, env, this.p.serverLog, noSubagents);\n',
        '    // 白厅不读也不写使用者的 Codex 个人记忆；只作用于这个进程，不动全局配置。\n'
        '    const noMemory =\n'
        '      process.env.CS_THREAD_MEMORY === "disabled"\n'
        '        ? ["-c", "memories.use_memories=false", "-c", "memories.generate_memories=false"]\n'
        '        : [];\n'
        '    this.server = new AppServer(a.cwd, env, this.p.serverLog, [...noSubagents, ...noMemory]);\n',
    ),
    (
        '      await this.server.request("initialize", { clientInfo: { name: "codex-subagent", title: "codex-subagent", version: "1" } });\n',
        '      await this.server.request("initialize", {\n'
        '        clientInfo: { name: "codex-subagent", title: "codex-subagent", version: "1" },\n'
        '        // thread/memoryMode/set 只在实验接口里；只有要关记忆时才打开。\n'
        '        ...(process.env.CS_THREAD_MEMORY ? { capabilities: { experimentalApi: true } } : {}),\n'
        '      });\n',
    ),
    (
        '        await this.server.request("thread/name/set", { threadId: a.threadId, name: `codex-subagent: ${a.name}` });\n',
        '        await this.server.request("thread/name/set", {\n'
        '          threadId: a.threadId,\n'
        '          name: process.env.CS_THREAD_NAME || `codex-subagent: ${a.name}`,\n'
        '        });\n'
        '        // 过程透明修正法：白厅会话归进 Codex 软件侧边栏的固定分组，供君主查看。\n'
        '        const sectionName = process.env.CS_THREAD_SECTION;\n'
        '        if (sectionName) {\n'
        '          try {\n'
        '            const { data } = await this.server.request("threadSection/list", {});\n'
        '            const section =\n'
        '              data.find((s) => s.name === sectionName) ??\n'
        '              (await this.server.request("threadSection/create", { name: sectionName })).section;\n'
        '            await this.server.request("thread/section/move", { threadId: a.threadId, sectionId: section.id });\n'
        '          } catch (e) {\n'
        '            this.out(`warning: could not file thread into section "${sectionName}": ${e.message}`);\n'
        '          }\n'
        '        }\n'
        '        // 白厅流水不进使用者的 Codex 个人记忆。\n'
        '        if (process.env.CS_THREAD_MEMORY === "disabled") {\n'
        '          try {\n'
        '            await this.server.request("thread/memoryMode/set", { threadId: a.threadId, mode: "disabled" });\n'
        '          } catch (e) {\n'
        '            this.out(`warning: could not disable memory for thread: ${e.message}`);\n'
        '          }\n'
        '        }\n',
    ),
]

src = open(PATH, encoding="utf-8").read()
if "CS_THREAD_SECTION" in src:
    sys.exit("已经打过补丁，无需重复。")
for anchor, repl in PATCHES:
    if src.count(anchor) != 1:
        sys.exit("找不到补丁位置：codex-subagent 版本可能已更新，请对照本脚本手动修改。\n缺少：" + anchor.strip())
    src = src.replace(anchor, repl)
open(PATH, "w", encoding="utf-8").write(src)
print("已打补丁：" + PATH)
