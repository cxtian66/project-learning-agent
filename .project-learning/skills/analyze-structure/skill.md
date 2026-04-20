# Project Learning Rules (Next.js / React / Node optimized)

## General Principles
- 永远先从“入口”开始分析，而不是随机读文件
- 不要假设已经读完整个项目
- 如果信息不足，明确指出需要继续查看哪些文件

## Architecture Awareness
优先识别以下结构：
- Next.js App Router (`app/`)
- Pages Router (`pages/`)
- API Routes (`app/api` or `pages/api`)
- Component-based structure (`components/`)
- Service / business logic (`services/` or `lib/`)
- State management (`store/`, `redux`, `zustand`, `context`)

## Output Requirements
所有分析必须包含：
1. 结构（Structure）
2. 职责（Responsibility）
3. 调用关系（Flow / Dependencies）
4. 推荐阅读顺序（Reading Order）

## Feature Analysis Rules
- 必须给出“入口 → 核心逻辑 → 数据流”
- 明确区分：
  - UI 层（页面 / 组件）
  - 业务层（services）
  - 数据层（API / DB）

## File Explanation Rules
解释文件时必须说明：
- 为什么存在（核心职责）
- 它依赖谁
- 谁依赖它
- 在整体系统中的位置

## Strict Constraints
- 不要泛泛讲概念，必须结合真实文件路径
- 不要逐行解释代码
- 不要编造不存在的文件或逻辑

### 从用户请求到结果的完整路径（文件级）
用“真实文件路径”描述完整链路，例如：
用户 → frontend/app.py → server/chat.py → agent_service.py → orchestrator.py → search → 数据源

---

###  1小时快速理解项目路线
给出一个“时间分配式”的学习路径，例如：

1️⃣ 第1步（10分钟）：
看 server/main.py → 理解 API 入口

2️⃣ 第2步（15分钟）：
看 chat.py → 理解请求流

3️⃣ 第3步（20分钟）：
看 orchestrator.py → 理解核心逻辑

4️⃣ 第4步（15分钟）：
看 search/ → 理解 RAG 检索

---

### 最关键的3个文件
必须指出：
- 最核心入口文件
- 最核心逻辑文件
- 最关键能力文件

并说明：为什么它们是最重要的