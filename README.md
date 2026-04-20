# Project Learning Agent

一个面向 Next.js、React、Node.js 项目的“项目学习助手”仓库。

它的目标不是直接生成业务代码，而是帮助开发者更快理解一个陌生项目，包括：

- 项目整体结构怎么组织
- 某个功能的入口和调用链在哪里
- 某个关键文件为什么存在、依赖谁、被谁依赖
- 如果只给你 30 分钟或 1 小时，应该按什么顺序读代码

这个仓库同时提供两种能力形态：

- 通用规则 + agent/skills 模板
- Python CLI 原型

## 适用场景

适合下面这些场景：

- 新人接手一个陌生项目，想快速建立整体认知
- 想定位某个功能的真实入口和调用链
- 想理解某个关键文件在系统中的职责和位置
- 想把“带人读项目”的提示词、agent 和技能模板复用到别的项目里
- 想通过 CLI 把项目分析规则变成可执行工具

## 项目结构

### 通用规则

- [AGENTS.md](./AGENTS.md)

这是整个仓库的通用主规则，平台无关。

它定义了项目分析时的核心原则，例如：

- 永远先从入口开始分析
- 必须区分 UI 层、业务层、数据层
- 输出结构、职责、调用关系、推荐阅读顺序
- 不要编造不存在的文件或逻辑

### Agent 定义

- [.project-learning/agents/learning-agent.md](./.project-learning/agents/learning-agent.md)

这是“项目学习助手”的 agent 决策层，负责根据用户问题类型决定应该优先采用哪种分析方式。

它主要覆盖三类问题：

- 问整个项目
- 问某个功能
- 问某个具体文件

对于更复杂的问题，它会组合多种技能，先建立全局地图，再定位功能链路，最后解释关键文件。

### Skills 模板

- [.project-learning/skills/analyze-structure/skill.md](./.project-learning/skills/analyze-structure/skill.md)
- [.project-learning/skills/map-feature/skill.md](./.project-learning/skills/map-feature/skill.md)
- [.project-learning/skills/explain-file/skill.md](./.project-learning/skills/explain-file/skill.md)

这三个技能分别负责：

- `analyze-structure`
  负责整体结构分析、入口识别、阅读顺序设计

- `map-feature`
  负责根据功能名称追踪入口、调用链、关键文件和分层结构

- `explain-file`
  负责解释单个文件为什么存在、依赖谁、被谁依赖、位于系统哪一环

### Python CLI

- [project_agent/cli.py](./project_agent/cli.py)
- [project_agent/context.py](./project_agent/context.py)
- [project_agent/llm.py](./project_agent/llm.py)
- [pyproject.toml](./pyproject.toml)

这是一个最小 Python CLI 原型，用来把项目学习规则变成可执行命令。

它目前支持三类操作：

- `explain-project`
- `explain-file`
- `map-feature`

## 两种使用方式

### 方式 A：作为规则 / Agent 使用

如果你想在 AI 工具里测试或使用这套“项目学习助手”，推荐把下面这些文件复制到目标项目根目录：

- `AGENTS.md`
- `.project-learning/agents/learning-agent.md`
- `.project-learning/skills/analyze-structure/skill.md`
- `.project-learning/skills/map-feature/skill.md`
- `.project-learning/skills/explain-file/skill.md`

然后在支持项目上下文的 AI 工具中打开目标项目，直接围绕真实代码提问。

推荐优先测试的问题：

- “解释一下这个项目”
- “这个项目的入口在哪里？”
- “登录功能的调用链是什么？”
- “解释一下这个 service 文件”
- “如果我只有 1 小时，应该按什么顺序读这个仓库？”

### 方式 B：作为 CLI 使用

如果你想通过命令行直接触发项目分析，可以使用 Python CLI。

安装方式：

```bash
python -m pip install -e .
```

也可以不安装，直接运行模块：

```bash
python -m project_agent --help
```

## CLI 命令

```bash
project-agent explain-project .
project-agent explain-file AGENTS.md
project-agent map-feature login .
project-agent explain-project . --print-prompt
```

### 命令说明

- `project-agent explain-project <path>`
  分析一个项目的整体结构、职责、调用关系和推荐阅读顺序

- `project-agent explain-file <file>`
  解释某个文件的职责、依赖关系、系统位置和阅读重点

- `project-agent map-feature <keyword> <path>`
  根据功能关键词定位入口、关键文件和调用链

- `--print-prompt`
  只打印组装后的 prompt，不实际调用模型接口

## CLI 工作方式

CLI 的主流程是：

用户命令  
→ [project_agent/cli.py](./project_agent/cli.py) 解析命令  
→ [project_agent/context.py](./project_agent/context.py) 收集项目文件并组装上下文  
→ [AGENTS.md](./AGENTS.md) 作为规则注入  
→ [project_agent/llm.py](./project_agent/llm.py) 调用 OpenAI-compatible API  
→ 输出结构化分析结果

## 环境变量

当你需要实际调用模型时，需要配置以下环境变量：

```powershell
$env:PROJECT_AGENT_API_KEY="your-key"
$env:PROJECT_AGENT_MODEL="gpt-4.1-mini"
$env:PROJECT_AGENT_BASE_URL="https://api.openai.com/v1"
```

说明：

- `PROJECT_AGENT_API_KEY`
  必填，模型接口密钥

- `PROJECT_AGENT_MODEL`
  可选，默认是 `gpt-4.1-mini`

- `PROJECT_AGENT_BASE_URL`
  可选，默认是 `https://api.openai.com/v1`

## 推荐测试方式

如果你想测试这套 agent 在真实项目里的效果，最推荐的方式不是只在当前仓库里提问，而是：

1. 选一个真实的 Next.js / React / Node 项目
2. 把 `AGENTS.md` 和 `.project-learning/` 复制到该项目根目录
3. 在支持项目上下文的 AI 工具中打开那个项目
4. 提问结构分析、功能映射和文件解释类问题

推荐测试顺序：

1. “解释一下这个项目”
2. “这个项目应该从哪里开始看？”
3. “某个功能的调用链是什么？”
4. “解释一下某个关键文件”
5. “如果我只有 30 分钟，怎么快速理解这个仓库？”

## 示例问题

这套规则 / agent / CLI 比较适合回答下面这些问题：

- “解释一下这个项目”
- “这个项目的入口在哪里？”
- “登录功能从入口到数据层怎么走？”
- “这个 route 文件为什么存在？”
- “这个 service 在系统里起什么作用？”
- “帮我给出这个仓库的推荐阅读顺序”

## 当前状态

当前仓库已经包含：

- 通用项目学习规则
- 项目学习 agent 决策层
- 3 个核心 skills 模板
- 一个可运行的 Python CLI 原型

当前 CLI 更偏向最小可用版本，重点在于验证这套规则是否能落地为工具。

## 后续可扩展方向

后续可以继续增强：

- 更强的项目入口识别
- 更聪明的功能链路追踪
- 更稳定的关键文件筛选
- 多平台兼容层整理
- 更丰富的输出格式，例如 JSON 或报告模式

## 说明

- `AGENTS.md` 是通用规则主入口
- `.project-learning/` 更适合作为 agent / skills 资产目录
- `project_agent/` 是 CLI 运行时代码

如果你只想复用规则，可以只使用 `AGENTS.md` 和 `.project-learning/`。  
如果你想走命令行工具链，则使用 `project_agent/` 和 `pyproject.toml`。
