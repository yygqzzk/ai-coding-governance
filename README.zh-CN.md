# AI Coding Governance

[English](README.md) · [Skill 入口](skills/ai-coding-governance/SKILL.md) · [动手验证](evals/README.md)

让下一位编码 Agent 看得懂项目的架构边界，知道改动可能影响谁，也能证明改对了。

这套 Skill 从一次真实任务出发。它会沿着用户操作找到代码入口、负责写入状态的模块和测试，检查现有文档在哪一步让人走错，再按项目需要调整指令、开发规范、测试流程或项目级 Skill。已有指引足够时，可以零改动。

## 让 AI 帮你安装

把下面这句话发给能联网并操作本机文件的编程助手。

```text
请为当前编程工具安装 ai-coding-governance 并验证能否识别。按这份指南操作 https://raw.githubusercontent.com/yygqzzk/ai-coding-governance/main/INSTALL.zh-CN.md
```

装好后，在目标项目打开新会话，试试这句话。

```text
用 ai-coding-governance 检查这个项目的开发指引和测试，指出容易漏掉的调用方和容易选错的验证命令。只给建议，不改文件。
```

## 免安装体验

```text
按这份指南诊断当前项目，列出优先解决的问题和证据。不安装，不改文件。https://github.com/yygqzzk/ai-coding-governance/releases/latest/download/ai-coding-governance.md
```

如果助手无法访问链接，可以上传[单文件指南](https://github.com/yygqzzk/ai-coding-governance/releases/latest/download/ai-coding-governance.md)和相关项目文件。

## 一条命令安装到个人目录

选一种方式安装即可。已通过 AI 安装的用户可以跳过本节。运行前请先查看[安装脚本](install.py)。它需要 Python 3.9+，默认安装到 `~/.agents/skills/`，适用于 Codex、Pi、Antigravity 等工具。它会校验发布包的 SHA-256，保留相同副本，遇到本地改动或软链接时停止。

**macOS / Linux**（终端）

```sh
(f=$(mktemp) && trap 'rm -f "$f"' EXIT && curl -fsSL https://raw.githubusercontent.com/yygqzzk/ai-coding-governance/main/install.py -o "$f" && python3 -I -B "$f" --lang zh)
```

**Windows**（PowerShell 5.1 或 7，需有 `py` 启动器）

```powershell
& { $ErrorActionPreference = 'Stop'; $f = New-TemporaryFile; try { Invoke-WebRequest -UseBasicParsing 'https://raw.githubusercontent.com/yygqzzk/ai-coding-governance/main/install.py' -OutFile $f.FullName; py -3 -I -B -X utf8 $f.FullName --lang zh; if ($LASTEXITCODE) { throw $LASTEXITCODE } } finally { Remove-Item -LiteralPath $f.FullName } }
```

如果 Windows 上只有 `python`，把命令里的 `py -3` 换成 `python`。在命令中将 `--lang zh` 换成以下参数即可调整安装方式。

| 需求 | 参数 |
| --- | --- |
| 先预览安装位置 | `--lang zh --dry-run` |
| 安装到 Claude Code 个人目录 | `--lang zh --agent claude-code` |
| 用英文显示安装结果 | `--lang en` |

其他工具见[安装目录表](INSTALL.zh-CN.md)。安装后打开新会话，在技能列表中确认 `ai-coding-governance`。脚本不会自动更新或覆盖旧版本。

## 其他安装方式

### 用 skills CLI 安装到项目

如果要把可编辑的副本随项目一起维护，准备 Node.js 22.20+ 和 Git，在**目标项目根目录**运行下面一条命令。按提示选择工具，也可在末尾加 `--agent claude-code` 等[工具标识](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)。先确认项目和个人目录中没有重复副本。

**macOS / Linux**

```sh
npx skills@1.11.0 add https://github.com/yygqzzk/ai-coding-governance/tree/2e97a2cee13bec65e1eaf37002f4acbc324af96f/skills/ai-coding-governance --copy
```

**Windows PowerShell / CMD**

```powershell
npx.cmd skills@1.11.0 add https://github.com/yygqzzk/ai-coding-governance/tree/2e97a2cee13bec65e1eaf37002f4acbc324af96f/skills/ai-coding-governance --copy
```

命令固定了安装器版本和发布时的源码提交。核对 `skills-lock.json` 中的提交，再决定是否把副本和锁文件加入版本控制。后续更新需手动操作。

### 手动复制

解压[发布版 ZIP](https://github.com/yygqzzk/ai-coding-governance/releases/latest/download/ai-coding-governance.zip)，或使用本地源码。把整个 [Skill 目录](skills/ai-coding-governance/)复制到工具的项目级目录。最终路径应以 `ai-coding-governance/SKILL.md` 结尾。先检查是否已有同名副本。[安装测试](tests/check_install.py)覆盖以下目标。

| 项目级目录 | 安装器目标 |
| --- | --- |
| `.agents/skills/` | Codex、Pi、Antigravity CLI、GitHub Copilot、OpenCode、Cursor、Gemini CLI、Cline、Amp |
| `.claude/skills/` | Claude Code |
| `.windsurf/skills/` | Windsurf |
| `.roo/skills/` | Roo Code |

安装测试确认文件到达预期位置。请在所用工具的技能列表中确认加载，再[回放真实任务](evals/README.md)。个人目录、调用语法和自动选择行为随工具和版本而异。

<details>
<summary>哪些工具实际发现了这份 Skill？</summary>

2026 年 12 月 17 日在本机逐项检查了以下工具的技能列表或启动上下文。这些检查没有调用模型执行任务。

| 客户端 | 验证入口 |
| --- | --- |
| Claude Code 2.1.328 | 会话初始化命令列表 |
| GitHub Copilot CLI 1.0.103 | `copilot skill list --json` |
| OpenCode 1.19.4 | `opencode debug skill --pure` |
| Codex CLI 0.178.0 和桌面端内置引擎 0.178.0-alpha.5 | `codex debug prompt-input` |
| Pi 1.10.0 | 资源加载器返回的 Skill 列表 |
| Antigravity CLI 1.5.32 | `/skills` 菜单 |

</details>

<details>
<summary>开发时为读取 ~/.agents/skills/ 的工具创建个人软链接</summary>

在本仓库根目录运行。已有同名项时会停止，移动仓库后需要更新链接。

```sh
python3 -I -B - <<'PY'
from pathlib import Path
source = Path("skills/ai-coding-governance").resolve(strict=True)
dest = Path.home() / ".agents" / "skills"
dest.mkdir(parents=True, exist_ok=True)
(dest / source.name).symlink_to(source, target_is_directory=True)
PY
```

</details>

### 直接读取文件或上传附件

如果工具能读文件，直接让它读取 [SKILL.md](skills/ai-coding-governance/SKILL.md)，同时保留相邻的参考资料。如果只能提供一份指引，下载[单文件 Markdown](https://github.com/yygqzzk/ai-coding-governance/releases/latest/download/ai-coding-governance.md)，或者用 Python 3.9+ 在本仓库根目录运行以下命令。

```sh
python3 -I -B scripts/package_skill.py
```

把下载的 `ai-coding-governance.md`（本地构建时位于 `dist/`）作为任务指引上传，并提供相关项目文件。单文件版包含两份参考指南和许可证。同目录的 ZIP 包含完整可安装目录。无法访问仓库的对话只能根据你提供的材料做判断。

## 使用示例

> **只读诊断**　从最近一次缺陷修复和一条跨模块调用出发，找出会让 Agent 选错入口或漏测的地方。按风险给出路径、证据、最小改法和验收条件，不改文件。

> **限定范围落地**　直接整理当前项目的 AI 开发指令和架构文档。按真实业务入口写清谁能修改状态、哪些调用方受影响，只改文档，保留现有工作区改动。

> **治理和验证**　根据反复发生的错误，优化项目指令、测试与本地 Skill。可以改测试和检查脚本，跑受影响的检查。列出哪些结论只在本地成立，哪些还缺集成证据。

## 示例项目中的诊断结果

预约取消和超时都可能释放同一个名额。原来的开发指引只提到了超时任务，还给了一条能成功退出却匹配不到任何用例的测试命令。

| 观察到的问题 | 可落地的改动 | 验收方式 |
| --- | --- | --- |
| 只看 `worker.py` 会漏掉用户取消 | 在现有入口把超时和取消都指向 `Store.release`，说明一个预约最多归还一个名额 | 从任一入口都能找到另一条路径和共享写入点 |
| 测试筛选条件写成了 `spec_*.py` | 修正现有命令，检查实际运行的用例 | 原命令匹配 0 项，修正后运行 1 项 |
| 现有测试只覆盖先取消再超时 | 测试在范围内时补相反顺序，检查最终可用名额 | 两种顺序都只归还一次。并发和真实数据库仍需单独验证 |

[示例项目](evals/README.md)可以在本机生成。另一个例子只有一份脚本，改对 README 里的文件名就够了。

## 复用这套方法

1. **按任务找路。** 项目入口保留高频约束和“做什么时读哪里”。即使工具只展示 Skill 名称，关键限制也要能找到。
2. **把架构写成决策。** 用代码、调用方、历史决策和测试核对谁拥有状态、允许哪些依赖、出错怎么恢复。发现文档和实现冲突就列明差异。
3. **每条规则有一个维护位置。** 局部差异靠近模块。能机械判断的规则优先交给测试和 CI。只有重复发生、存在分支判断的流程才值得写成项目级 Skill。详见[放置指南](skills/ai-coding-governance/references/placement.md)。
4. **按行为和风险验收。** 小改动从相关用例开始，共享契约要核对两端，数据迁移需要相应的真实引擎。区分失败、跳过、受阻和未验证。详见[验证指南](skills/ai-coding-governance/references/verification.md)。
5. **回放一次真实任务。** 核对下一位 Agent 能找到哪条路径、会跑哪些测试，再用无关任务确认没有引入额外流程。入口移动、命令变化或同类错误再次出现时更新。

## 工具和边界

Skill 可独立阅读。可选[清点脚本](skills/ai-coding-governance/scripts/inventory.py)使用 Python 3.9+ 标准库，在 Git 工作区还需本机 Git。以下命令从本仓库根目录运行。

```sh
python3 -I -B skills/ai-coding-governance/scripts/inventory.py /path/to/project --limit 5
python3 -I -B -m unittest discover -s tests -v
```

脚本按文件名列出相对路径样本和数量，跳过符号链接和常见依赖、构建目录。Git 模式包含已跟踪文件及未被忽略的新文件，普通目录模式无法应用 Git 忽略规则。脚本不运行目标项目任务，不采集源码正文。路径本身也可能敏感，分享前请检查。候选测试数量无法说明测试覆盖率。

只读模式属于 Agent 工作约定，实际权限由你使用的工具和环境控制。执行模式遵循请求范围，不会因治理请求自动获得重构业务逻辑、发布或访问生产的授权。

欢迎用可复现的匿名案例改进这套方法。贡献前请阅读[贡献指南](CONTRIBUTING.md)，并按[评估指南](evals/README.md)复核受影响的场景。

## 许可证

本项目采用 [MIT 许可证](LICENSE)，允许商用和修改。复制本软件的全部或实质性部分时，请保留版权声明和许可声明。
