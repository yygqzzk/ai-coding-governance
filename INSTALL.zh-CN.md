# 安装 AI Coding Governance

[English](INSTALL.md)

用用户的语言回复。安装脚本用 `--lang zh` 输出简体中文，用 `--lang en` 输出英文。

只想体验时，读取[单文件指南](https://github.com/yygqzzk/ai-coding-governance/releases/latest/download/ai-coding-governance.md)，跳过安装。用户要求安装时，只为当前工具安装一份。默认安装到个人目录，仅在用户要求项目级安装时写入项目。

## 1. 确认安装位置

先确认当前编程工具和你能写入的机器。如果只能写入临时环境或远程工作区，先说明限制并提供免安装指南。检查工具的技能列表、个人目录和项目目录。已能加载时，告知来源并结束。保留已有链接和本地修改。

优先使用当前工具配置的技能目录。未自定义时，按下表选择个人目录。无法确定工具时，先询问用户。

| 工具 | 安装参数 | 个人目录 |
| --- | --- | --- |
| Codex、Pi、Antigravity、Copilot CLI、OpenCode、Cline | `--agent shared` | `~/.agents/skills/` |
| Claude Code | `--agent claude-code` | `~/.claude/skills/` 或 `$CLAUDE_CONFIG_DIR/skills/` |
| Cursor | `--agent cursor` | `~/.cursor/skills/` |
| Gemini CLI | `--agent gemini-cli` | `~/.gemini/skills/` |
| Windsurf | `--agent windsurf` | `~/.codeium/windsurf/skills/` |
| Roo Code | `--agent roo` | `~/.roo/skills/` |
| Amp | `--agent amp` | `~/.config/agents/skills/` |

其他位置用 `--skills-dir "<父目录>"` 代替 `--agent`，路径末尾不含技能名。项目级安装请查[项目目录表](README.zh-CN.md#手动复制)，显式指定路径。避免在个人和项目目录重复安装。

## 2. 安装发布版

在项目外新建临时目录，将 [install.py](https://raw.githubusercontent.com/yygqzzk/ai-coding-governance/main/install.py) 下载到其中。检查下载来源、脚本内容和目标。使用 Python 3.9+，按上表替换参数。以 macOS 或 Linux 上的 Claude Code 为例，在临时目录逐条运行。

```sh
python3 -I -B install.py --lang zh --agent claude-code --dry-run
python3 -I -B install.py --lang zh --agent claude-code
```

在 Windows 上把 `python3` 换成 `py -3`，或已确认版本符合要求的 `python`。预览不下载或写入文件。核对预览位置与目标工具一致后再安装。

脚本在创建技能目录前按内置 SHA-256 校验固定版本的 ZIP 包。内容相同的副本会保留。若目标是内容不同的目录、同名文件或链接，保留原件并报告冲突。不要提权、修改工具设置或换用其他安装器强行覆盖。

没有 Python 时，查看[发布页](https://github.com/yygqzzk/ai-coding-governance/releases/latest)，按公布的摘要核对 ZIP 包，将完整的 `ai-coding-governance/` 目录复制到新位置。有 Python 且离线时，可传入 `--archive "<对应版本的 ZIP 路径>"`。校验失败就停止。

## 3. 验证安装结果

检查 `ai-coding-governance/SKILL.md`、两份参考指南、`agents/openai.yaml`、清点脚本和许可证。通过当前工具的技能列表或启动上下文核对加载情况。Antigravity CLI 可用 `/skills`，Copilot CLI 可用 `copilot skill list --json`，OpenCode 可用 `opencode debug skill --pure`。仅报告匹配项和来源。

如果需要新会话才能确认，分别报告文件安装结果和工具识别状态。无需为验证识别情况启动付费模型任务或改动用户项目。

告诉用户安装位置，并提供一句只读诊断示例。

```text
用 ai-coding-governance 检查这个项目的开发指引和测试，引用具体文件并给出改进建议。不改文件。
```
