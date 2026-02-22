# DeerFlow 2.0 — 项目详细文档

## 1. 项目概述

- **项目名称**: DeerFlow (**D**eep **E**xploration and **E**fficient **R**esearch **Flow**)
- **定位**: 开源超级智能体 (Super Agent Harness)，编排子智能体、记忆系统和沙箱来执行几乎任何任务
- **版本**: 2.0（从零重写，与 v1 无代码关联）
- **许可**: MIT
- **仓库**: [github.com/bytedance/deer-flow](https://github.com/bytedance/deer-flow)
- **官网**: [deerflow.tech](https://deerflow.tech/)

DeerFlow 最初是一个深度研究框架，但社区将其应用场景远远拓展到了研究之外：数据流水线、幻灯片生成、仪表盘搭建、内容自动化工作流等。2.0 版本将其重新定位为"超级智能体运行时"——内置文件系统、记忆、技能、沙箱执行和子智能体编排能力。

### 整体架构

```mermaid
flowchart TD
    User["浏览器（用户）"]
    Nginx["Nginx 反向代理\n:2026"]
    Frontend["Next.js 前端\n:3000"]
    Gateway["FastAPI 网关\n:8001"]
    LangGraph["LangGraph 智能体服务\n:2024"]
    Sandbox["沙箱\n（本地 / Docker / K8s）"]
    LLM["LLM 提供商\n（OpenAI / Anthropic / DeepSeek 等）"]
    MCP["MCP 服务器\n（GitHub / 文件系统等）"]
    Memory["长期记忆\n（JSON 文件）"]
    Skills["技能系统\n(/mnt/skills)"]

    User -->|HTTP / WebSocket| Nginx
    Nginx -->|"/ (非API路由)"| Frontend
    Nginx -->|"/api/langgraph/*"| LangGraph
    Nginx -->|"/api/* (其他)"| Gateway

    LangGraph -->|工具调用| Sandbox
    LangGraph -->|模型推理| LLM
    LangGraph -->|MCP 工具| MCP
    LangGraph -->|读取技能| Skills
    LangGraph -->|读写记忆| Memory

    Gateway -->|模型列表| LLM
    Gateway -->|技能管理| Skills
    Gateway -->|记忆 API| Memory
    Gateway -->|文件服务| Sandbox
```

---

## 2. 技术栈

| 层级 | 技术选型 |
|------------|----------------|
| `语言` | Python 3.12（后端）、TypeScript（前端） |
| `后端框架` | LangGraph + LangChain（智能体运行时）、FastAPI + Uvicorn（网关） |
| `前端框架` | Next.js 16（App Router）、React 19 |
| `UI 组件库` | Shadcn UI、Radix UI、Tailwind CSS 4、Lucide Icons、Motion、GSAP |
| `状态管理` | TanStack React Query（服务端状态）、React Context（局部 UI 状态）、localStorage（设置） |
| `AI SDK` | `@langchain/langgraph-sdk`、`@langchain/core`、Vercel AI SDK |
| `代码编辑器` | CodeMirror 6 |
| `Markdown 渲染` | remark-gfm、remark-math、rehype-katex、rehype-raw、Shiki |
| `沙箱运行时` | agent-sandbox（Docker / Apple Container / 本地） |
| `反向代理` | Nginx |
| `容器编排` | Docker Compose、Kubernetes（可选的 Provisioner） |
| `包管理` | uv（Python）、pnpm（Node.js） |

### 关键 Python 依赖

| 包 | 用途 |
|---|------|
| `langgraph>=1.0.6` | 智能体图运行时 |
| `langchain>=1.2.3` | LLM 抽象、工具链 |
| `langchain-openai`、`langchain-deepseek` | LLM 提供商适配 |
| `langchain-mcp-adapters` | MCP 协议集成 |
| `fastapi>=0.115.0` | 网关 REST API |
| `agent-sandbox>=0.0.19` | 沙箱执行 |
| `tavily-python`、`firecrawl-py`、`ddgs` | 网络搜索和抓取 |
| `tiktoken` | Token 计数 |
| `duckdb` | 数据处理 |
| `kubernetes` | K8s Pod 编排 |

---

## 3. 目录结构

```
deer-flow/
├── backend/                        # Python 后端
│   ├── src/
│   │   ├── agents/                 # 核心智能体
│   │   │   ├── lead_agent/         # 主智能体工厂 + 系统提示
│   │   │   │   ├── agent.py        # make_lead_agent() 入口
│   │   │   │   └── prompt.py       # 系统提示构建
│   │   │   ├── middlewares/        # 11 个中间件
│   │   │   ├── memory/             # 记忆更新器、队列、提示
│   │   │   └── thread_state.py     # 线程状态定义
│   │   ├── community/              # 社区集成
│   │   │   ├── aio_sandbox/        # Docker/K8s 沙箱提供者
│   │   │   ├── firecrawl/          # Firecrawl 网页抓取
│   │   │   ├── image_search/       # DuckDuckGo 图片搜索
│   │   │   ├── jina_ai/            # Jina AI 网页获取
│   │   │   └── tavily/             # Tavily 网络搜索
│   │   ├── config/                 # 配置加载器
│   │   ├── gateway/                # FastAPI 网关
│   │   │   └── routers/            # REST API 路由
│   │   ├── mcp/                    # MCP 客户端 + 工具
│   │   ├── models/                 # LLM 工厂
│   │   ├── reflection/             # 动态类加载器
│   │   ├── sandbox/                # 沙箱抽象层
│   │   │   └── local/              # 本地沙箱实现
│   │   ├── skills/                 # 技能加载器
│   │   ├── subagents/              # 子智能体系统
│   │   │   └── builtins/           # 内置子智能体
│   │   ├── tools/                  # 工具注册表
│   │   │   └── builtins/           # 内置工具
│   │   └── utils/                  # 工具函数
│   ├── langgraph.json              # LangGraph 注册配置
│   └── pyproject.toml              # Python 依赖
├── frontend/                       # Next.js 前端
│   ├── src/
│   │   ├── app/                    # App Router 路由
│   │   │   ├── workspace/chats/    # 聊天页面
│   │   │   └── mock/               # 静态演示 Mock API
│   │   ├── components/
│   │   │   ├── workspace/          # 聊天 UI 组件
│   │   │   ├── landing/            # 落地页组件
│   │   │   └── ui/                 # Shadcn 基础组件
│   │   └── core/                   # 业务逻辑层
│   │       ├── api/                # LangGraph 客户端
│   │       ├── threads/            # 会话管理
│   │       ├── messages/           # 消息处理
│   │       ├── i18n/               # 国际化（中英文）
│   │       └── ...                 # 模型/技能/记忆/上传等
├── skills/                         # 智能体技能
│   ├── public/                     # 16 个内置技能
│   └── custom/                     # 用户自定义技能
├── docker/
│   ├── docker-compose-dev.yaml     # Docker 开发环境
│   ├── nginx/                      # Nginx 配置
│   └── provisioner/                # K8s 沙箱管理器
├── scripts/                        # 构建和运维脚本
├── config.example.yaml             # 主配置模板
├── .env.example                    # API 密钥模板
├── extensions_config.example.json  # MCP 和技能配置模板
└── Makefile                        # 统一开发命令
```

---

## 4. 核心流程

### 4.1 请求处理全流程

```mermaid
sequenceDiagram
    participant 用户
    participant Nginx
    participant 前端
    participant LangGraph as LangGraph 服务
    participant 主智能体 as Lead Agent
    participant 中间件 as 中间件链
    participant 沙箱 as Sandbox
    participant LLM

    用户->>Nginx: 发送消息
    Nginx->>前端: WebSocket/SSE
    前端->>Nginx: POST /api/langgraph/threads/{id}/runs/stream
    Nginx->>LangGraph: 转发到 :2024

    LangGraph->>主智能体: 调用 make_lead_agent
    主智能体->>中间件: 通过 11 个中间件处理
    Note over 中间件: ThreadData → Uploads → Sandbox<br/>→ DanglingToolCall → Summarization<br/>→ TodoList → Title → Memory<br/>→ ViewImage → SubagentLimit<br/>→ Clarification

    主智能体->>LLM: 生成回复（含工具调用）
    LLM-->>主智能体: 工具调用 / 文本回复

    alt 工具调用：bash / 文件操作
        主智能体->>沙箱: 执行命令 / 读写文件
        沙箱-->>主智能体: 执行结果
    end

    alt 工具调用：task（子智能体）
        主智能体->>LangGraph: 创建子智能体
        LangGraph->>沙箱: 子智能体执行
        沙箱-->>LangGraph: 子智能体结果
        LangGraph-->>主智能体: 汇总结果
    end

    主智能体-->>LangGraph: 流式返回
    LangGraph-->>Nginx: SSE 事件流
    Nginx-->>前端: 流式传输到 UI
    前端-->>用户: 渲染消息
```

---

## 5. 技能系统（Skills）详解

技能是 DeerFlow 最核心的扩展机制之一。每个技能是一个结构化的能力模块，包含工作流定义、最佳实践和辅助资源。

### 5.1 技能目录结构

```
skills/
├── public/                         # 内置技能（随仓库提交）
│   ├── deep-research/
│   │   ├── SKILL.md                # 技能定义文件
│   │   ├── scripts/                # 可执行脚本（Python/Bash）
│   │   ├── references/             # 参考文档和示例
│   │   └── assets/                 # 模板和资源
│   ├── frontend-design/
│   ├── chart-visualization/
│   ├── data-analysis/
│   ├── image-generation/
│   ├── ppt-generation/
│   ├── podcast-generation/
│   ├── video-generation/
│   ├── pdf-processing/
│   ├── consulting-analysis/
│   ├── github-deep-research/
│   ├── skill-creator/
│   ├── find-skills/
│   ├── surprise-me/
│   ├── vercel-deploy-claimable/
│   └── web-design-guidelines/
└── custom/                         # 用户自定义技能（gitignored）
    └── your-custom-skill/
        └── SKILL.md
```

### 5.2 SKILL.md 格式

每个技能通过 `SKILL.md` 文件定义，包含 YAML 前置元数据和 Markdown 内容：

```markdown
---
name: deep-research
description: Use this skill instead of WebSearch for ANY question requiring web research...
license: Complete terms in LICENSE.txt
allowed-tools: web_search, web_fetch, read_file, write_file
metadata: ...
---

# Deep Research Skill

## Workflow
1. 分析用户需求...
2. 执行搜索...
3. 整合结果...

## References
- See `references/search-strategies.md` for search strategies
- See `scripts/analyze.py` for data analysis
```

**前置元数据字段**：

| 字段 | 必填 | 说明 |
|------|------|------|
| `name` | 是 | 技能标识符，kebab-case 格式（`[a-z0-9-]+`），最长 64 字符 |
| `description` | 是 | 技能用途描述，最长 1024 字符，不含 `<` `>` |
| `license` | 否 | 许可声明 |
| `allowed-tools` | 否 | 允许使用的工具列表（保留字段，当前未实现过滤） |
| `metadata` | 否 | 额外元数据 |

### 5.3 技能生命周期

```mermaid
flowchart TD
    A["1. 发现 (Discovery)"] --> B["2. 解析 (Parsing)"]
    B --> C["3. 加载 (Loading)"]
    C --> D["4. 注入 (Injection)"]
    D --> E["5. 执行 (Execution)"]

    A1["扫描 skills/public 和 skills/custom\n寻找包含 SKILL.md 的子目录"] --> A
    B1["parser.py: 正则提取 YAML 前置元数据\n解析 name, description, license"] --> B
    C1["loader.py: 读取 extensions_config.json\n设置 enabled 状态，过滤已启用技能"] --> C
    D1["prompt.py: 生成 skill_system XML\n注入到智能体系统提示中"] --> D
    E1["智能体使用 read_file 读取 SKILL.md\n按需加载引用的子资源"] --> E
```

#### 第 1 步：发现（Discovery）

`load_skills()` 函数扫描 `skills/public` 和 `skills/custom` 两个目录，查找每个包含 `SKILL.md` 的子目录：

```python
# backend/src/skills/loader.py
for category in ["public", "custom"]:
    category_path = skills_path / category
    for skill_dir in category_path.iterdir():
        if not skill_dir.is_dir():
            continue
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.exists():
            continue
        skill = parse_skill_file(skill_file, category=category)
        if skill:
            skills.append(skill)
```

技能路径解析优先级：
1. `config.yaml` 中的 `skills.path` 配置
2. 默认路径：`backend/../skills`（即项目根目录下的 `skills/`）

#### 第 2 步：解析（Parsing）

`parse_skill_file()` 使用正则表达式提取 YAML 前置元数据：

```python
# backend/src/skills/parser.py
front_matter_match = re.match(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL)
# 简单的 key:value 行解析
for line in front_matter.split("\n"):
    if ":" in line:
        key, value = line.split(":", 1)
        metadata[key.strip()] = value.strip()
```

解析出的元数据构建为 `Skill` 数据类：

```python
# backend/src/skills/types.py
@dataclass
class Skill:
    name: str           # 技能名称
    description: str    # 技能描述
    license: str | None # 许可信息
    skill_dir: Path     # 技能目录路径
    skill_file: Path    # SKILL.md 文件路径
    category: str       # 'public' 或 'custom'
    enabled: bool       # 是否启用
```

`Skill` 类提供容器路径映射方法：
- `get_container_path()` → `/mnt/skills/{category}/{name}`
- `get_container_file_path()` → `/mnt/skills/{category}/{name}/SKILL.md`

#### 第 3 步：加载与启用状态（Loading）

加载完成后，读取 `extensions_config.json` 确定每个技能的启用状态：

```python
extensions_config = ExtensionsConfig.from_file()
for skill in skills:
    skill.enabled = extensions_config.is_skill_enabled(skill.name, skill.category)
```

启用状态判断逻辑：
- 如果 `extensions_config.json` 中有该技能的配置 → 使用配置值
- 如果没有配置 → `public` 和 `custom` 类别默认启用

#### 第 4 步：注入系统提示（Injection）

`get_skills_prompt_section()` 将所有已启用技能注入到智能体的系统提示中：

```xml
<skill_system>
You have access to skills that provide optimized workflows for specific tasks.

**Progressive Loading Pattern:**
1. When a user query matches a skill's use case, immediately call `read_file`
   on the skill's main file using the path attribute provided below
2. Read and understand the skill's workflow and instructions
3. The skill file contains references to external resources under the same folder
4. Load referenced resources only when needed during execution
5. Follow the skill's instructions precisely

**Skills are located at:** /mnt/skills

<available_skills>
    <skill>
        <name>deep-research</name>
        <description>Use this skill for ANY question requiring web research...</description>
        <location>/mnt/skills/public/deep-research/SKILL.md</location>
    </skill>
    <skill>
        <name>frontend-design</name>
        <description>Create distinctive, production-grade frontend interfaces...</description>
        <location>/mnt/skills/public/frontend-design/SKILL.md</location>
    </skill>
    ...
</available_skills>
</skill_system>
```

#### 第 5 步：渐进式加载执行（Progressive Loading）

这是 DeerFlow 技能系统的核心设计思想——**渐进式加载**不是一个特殊的 API，而是一种行为模式：

1. 智能体根据用户请求匹配技能描述
2. 使用 `read_file` 工具读取对应的 `SKILL.md`
3. 理解技能定义的工作流和指令
4. **仅在执行过程中需要时**才加载引用的子资源（scripts、references、assets 等）
5. 严格遵循技能指令执行

这种设计保持了上下文窗口的精简，即使使用 Token 敏感的模型也能高效运行。

### 5.4 技能管理 API

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/skills` | GET | 列出所有技能（包括启用和禁用的） |
| `/api/skills/{name}` | GET | 获取单个技能详情 |
| `/api/skills/{name}` | PUT | 更新技能启用状态，写入 `extensions_config.json` |
| `/api/skills/install` | POST | 从 `.skill` ZIP 包安装自定义技能 |

### 5.5 自定义技能安装流程

```mermaid
flowchart TD
    A["POST /api/skills/install\n{thread_id, path}"] --> B["解析虚拟路径\n/mnt/user-data/outputs/xxx.skill"]
    B --> C{"文件验证"}
    C -->|".skill 扩展名\n有效 ZIP 格式"| D["解压到临时目录"]
    C -->|"无效"| E["返回 400 错误"]
    D --> F{"校验 SKILL.md"}
    F -->|"name: kebab-case ≤64字符\ndescription: 无<> ≤1024字符"| G{"检查是否已存在"}
    F -->|"校验失败"| H["返回 400 错误"]
    G -->|"不存在"| I["复制到 skills/custom/{name}/"]
    G -->|"已存在"| J["返回 409 冲突"]
    I --> K["返回成功"]
```

---

## 6. 智能体系统（Agent）详解

### 6.1 主智能体工厂 — `make_lead_agent`

这是注册在 `langgraph.json` 中的入口函数：

```json
{"graphs": {"lead_agent": "src.agents:make_lead_agent"}}
```

构建步骤：

1. **读取运行时配置**：从 `RunnableConfig.configurable` 获取 `thinking_enabled`、`model_name`、`is_plan_mode`、`subagent_enabled`、`max_concurrent_subagents`
2. **创建模型**：`create_chat_model(name=model_name, thinking_enabled=thinking_enabled)`
3. **加载工具**：`get_available_tools(model_name=..., subagent_enabled=...)`
4. **构建中间件链**：`_build_middlewares(config)`（11 个中间件按序排列）
5. **构建系统提示**：`apply_prompt_template(subagent_enabled=..., max_concurrent_subagents=...)`
6. **创建智能体**：`create_agent(model, tools, middleware, system_prompt, state_schema=ThreadState)`

### 6.2 系统提示结构

系统提示由多个 XML 块组成，每个块负责不同的功能：

| 区块 | 内容 |
|------|------|
| `<role>` | "You are DeerFlow 2.0, an open-source super agent." |
| `<memory>` | 注入的用户记忆（工作背景、个人背景、当前关注点、历史）|
| `<thinking_style>` | 先澄清、再计划、后执行；子智能体分解策略 |
| `<clarification_system>` | 何时使用 `ask_clarification`（5 种类型：缺失信息、模糊需求、方案选择、风险确认、建议）|
| `<skill_system>` | 渐进式加载指令 + 可用技能列表 |
| `<subagent_system>` | 仅在启用子智能体时注入；DECOMPOSE / DELEGATE / SYNTHESIZE 工作流 |
| `<working_directory>` | 文件路径说明：`/mnt/user-data/{uploads,workspace,outputs}` |
| `<response_style>` | 清晰、简洁、自然、面向行动 |
| `<citations>` | `web_search` 后的引用格式 |
| `<critical_reminders>` | 关键提醒：优先澄清、使用技能、输出文件、语言一致 |
| `<current_date>` | 当前日期 |

### 6.3 线程状态（ThreadState）

`ThreadState` 扩展了 LangGraph 的 `AgentState`：

```python
class ThreadState(AgentState):
    sandbox: SandboxState | None          # 沙箱 ID
    thread_data: ThreadDataState | None   # 线程目录路径
    title: str | None                     # 自动生成的标题
    artifacts: list[str]                  # 产出文件列表（自定义 Reducer）
    todos: list | None                    # 计划模式待办列表
    uploaded_files: list[dict] | None     # 用户上传文件
    viewed_images: dict[str, ViewedImageData]  # 已查看图片（自定义 Reducer）
```

**自定义 Reducer**：
- `merge_artifacts`：合并并去重文件路径列表，保持顺序
- `merge_viewed_images`：合并图片字典；传空字典 `{}` 可清空所有已查看图片

---

## 7. 中间件系统（Middleware）详解

中间件是智能体处理流程中的拦截器，按固定顺序执行。每个中间件在不同的钩子（hook）上运行。

### 7.1 中间件链执行顺序

```mermaid
flowchart LR
    A["① ThreadData\nbefore_agent"] --> B["② Uploads\nbefore_agent"]
    B --> C["③ Sandbox\nbefore_agent"]
    C --> D["④ DanglingToolCall\nbefore_model"]
    D --> E["⑤ Summarization\n(可选)"]
    E --> F["⑥ TodoList\n(计划模式)"]
    F --> G["⑦ Title\nafter_agent"]
    G --> H["⑧ Memory\nafter_agent"]
    H --> I["⑨ ViewImage\nbefore_model"]
    I --> J["⑩ SubagentLimit\nafter_model"]
    J --> K["⑪ Clarification\nwrap_tool_call"]
```

### 7.2 各中间件详解

#### ① ThreadDataMiddleware — 线程数据目录

- **钩子**: `before_agent`
- **解决的问题**: 每个会话需要独立的文件存储空间
- **实现**:
  - 为每个 `thread_id` 创建独立目录：`backend/.deer-flow/threads/{thread_id}/user-data/`
  - 子目录：`workspace/`（工作目录）、`uploads/`（上传文件）、`outputs/`（输出文件）
  - `lazy_init=True` 时仅计算路径，`False` 时立即创建目录
- **写入状态**: `thread_data = {workspace_path, uploads_path, outputs_path}`

#### ② UploadsMiddleware — 上传文件注入

- **钩子**: `before_agent`
- **解决的问题**: 将用户上传的文件信息传递给智能体
- **实现**:
  - 列出 uploads 目录中的文件
  - 与已知的 `uploaded_files` 对比，找出新文件
  - 在最后一条 HumanMessage 前插入 `<uploaded_files>` XML 块
  - 支持 string 和 list 类型的消息内容
- **写入状态**: `uploaded_files`

#### ③ SandboxMiddleware — 沙箱初始化

- **钩子**: `before_agent`
- **解决的问题**: 确保沙箱在需要时可用
- **实现**:
  - `lazy_init=True`（默认）：此处不做任何操作，沙箱在首次工具调用时通过 `ensure_sandbox_initialized()` 延迟获取
  - `lazy_init=False`：立即从 Provider 获取沙箱
  - 沙箱按 `thread_id` 分配，同一会话复用
- **写入状态**: `sandbox = {sandbox_id}`

#### ④ DanglingToolCallMiddleware — 悬挂工具调用修复

- **钩子**: `before_model`
- **解决的问题**: 用户在工具执行中取消操作会导致 AIMessage 有 `tool_calls` 但缺少对应的 `ToolMessage`，LLM 无法处理不完整的工具调用序列
- **实现**:
  - 扫描消息历史，查找没有匹配 `ToolMessage` 的 `tool_call`
  - 为每个悬挂的 tool_call 插入一条合成的 `ToolMessage`（status=error，content="[Tool call was interrupted...]"）
  - 确保模型总是看到完整的工具调用序列

#### ⑤ SummarizationMiddleware — 上下文压缩

- **条件**: 仅在 `config.yaml` 中 `summarization.enabled: true` 时添加
- **解决的问题**: 长对话超出模型 Token 限制
- **实现**:
  - **触发条件**（OR 逻辑，满足任一即触发）：
    - `tokens: 15564`（Token 数达到阈值）
    - `messages: 50`（消息数达到阈值）
    - `fraction: 0.8`（占模型最大输入 Token 的比例）
  - **保留策略**：保留最近 10 条消息（可配置）
  - **执行**：使用轻量级模型对旧消息进行摘要，压缩后替换原消息
  - `trim_tokens_to_summarize: 15564` 限制发送给摘要模型的最大 Token 数

#### ⑥ TodoListMiddleware — 计划模式任务列表

- **条件**: 仅在 `is_plan_mode=True` 时添加
- **解决的问题**: 复杂任务需要结构化的执行计划

#### ⑦ TitleMiddleware — 自动标题生成

- **钩子**: `after_agent`
- **解决的问题**: 新会话需要自动生成标题
- **实现**:
  - **触发条件**: 配置启用、无标题、至少有一条用户消息和一条 AI 回复
  - 使用轻量级模型生成简短标题
  - 配置：`max_words: 6`、`max_chars: 60`
- **写入状态**: `title`

#### ⑧ MemoryMiddleware — 记忆队列

- **钩子**: `after_agent`
- **解决的问题**: 将对话内容异步提交给记忆系统
- **实现**:
  - 过滤消息：仅保留 HumanMessage 和不含 `tool_calls` 的 AIMessage
  - 将过滤后的消息加入 `MemoryUpdateQueue`
  - 实际记忆处理在后台异步完成

#### ⑨ ViewImageMiddleware — 图片注入

- **钩子**: `before_model`
- **条件**: 仅在模型 `supports_vision=True` 时添加
- **解决的问题**: 通过 `view_image` 工具加载的图片需要让视觉模型"看到"
- **实现**:
  - 检查最后一条 AIMessage 是否有 `view_image` 工具调用且所有调用已完成
  - 注入一条包含 base64 图片数据的 HumanMessage
  - 使用 `viewed_images` 状态中的缓存数据

#### ⑩ SubagentLimitMiddleware — 子智能体数量限制

- **钩子**: `after_model`
- **条件**: 仅在 `subagent_enabled=True` 时添加
- **解决的问题**: 模型可能一次生成超出限制的 `task` 工具调用
- **实现**:
  - 保留前 N 个 `task` 工具调用（N = `max_concurrent_subagents`，范围 [2, 4]）
  - 丢弃超出限制的调用
  - 确保子智能体负载可控

#### ⑪ ClarificationMiddleware — 澄清拦截

- **钩子**: `wrap_tool_call`
- **解决的问题**: 当智能体需要向用户提问时，必须停止执行并等待回复
- **实现**:
  - 拦截 `ask_clarification` 工具调用
  - **不执行**实际工具函数
  - 返回 `Command(goto=END)`，终止图执行
  - 添加 ToolMessage 包含格式化的澄清内容（问题、类型、上下文、选项）
  - 必须作为最后一个中间件，以确保能看到最终的模型输出

---

## 8. 子智能体系统（Sub-Agent）详解

### 8.1 架构概述

```mermaid
flowchart TD
    LeadAgent["主智能体\n(Lead Agent)"] -->|"调用 task 工具"| TaskTool["task_tool"]
    TaskTool --> Registry["SubagentRegistry\n查找子智能体配置"]
    Registry --> Executor["SubagentExecutor\n创建执行环境"]
    Executor --> Pool["线程池执行\n(scheduler: 3 workers\nexecution: 3 workers)"]
    Pool --> SubAgent1["子智能体 1\n(独立上下文)"]
    Pool --> SubAgent2["子智能体 2\n(独立上下文)"]
    Pool --> SubAgent3["子智能体 3\n(独立上下文)"]
    SubAgent1 --> Result["汇总结果"]
    SubAgent2 --> Result
    SubAgent3 --> Result
    Result --> LeadAgent
```

### 8.2 子智能体配置

```python
@dataclass
class SubagentConfig:
    name: str                    # 子智能体名称
    description: str             # 描述
    system_prompt: str           # 独立的系统提示
    tools: list[str] | None      # 工具白名单（None = 继承所有）
    disallowed_tools: list[str]  # 工具黑名单（默认 ["task"]）
    model: str = "inherit"       # "inherit" = 使用父模型
    max_turns: int = 50          # 最大对话轮数
    timeout_seconds: int = 900   # 超时时间（15 分钟）
```

### 8.3 内置子智能体

| 名称 | 工具范围 | 最大轮数 | 用途 |
|------|---------|---------|------|
| `general-purpose` | 所有工具，排除 `task`、`ask_clarification`、`present_files` | 50 | 通用复杂任务 |
| `bash` | 仅 `bash`、`ls`、`read_file`、`write_file`、`str_replace` | 30 | 纯命令行任务 |

关键设计：子智能体**不能**调用 `task` 工具（禁止嵌套），不能调用 `ask_clarification`（不能直接向用户提问），不能调用 `present_files`（不能直接呈现文件给用户）。

### 8.4 task 工具执行流程

```mermaid
sequenceDiagram
    participant 主智能体
    participant task_tool
    participant Executor as SubagentExecutor
    participant 子智能体
    participant 前端

    主智能体->>task_tool: 调用 task(subagent_type, prompt)
    task_tool->>task_tool: 查找子智能体配置
    task_tool->>task_tool: 获取父上下文（sandbox, thread_data, model）
    task_tool->>task_tool: 加载工具（subagent_enabled=False, 禁止嵌套）
    task_tool->>task_tool: 附加技能系统到子智能体提示
    task_tool->>Executor: execute_async(prompt)

    Executor->>子智能体: 在线程池中启动

    loop 每 5 秒轮询
        task_tool->>Executor: get_background_task_result(task_id)
        Executor-->>task_tool: 状态（RUNNING / COMPLETED / FAILED）
        task_tool-->>前端: SSE 事件（task_running / task_completed / task_failed）
    end

    子智能体-->>Executor: 返回结果
    Executor-->>task_tool: SubagentResult
    task_tool-->>主智能体: 结果字符串
```

**执行细节**：
- **双线程池**：`_scheduler_pool`（3 workers，调度）+ `_execution_pool`（3 workers，实际执行）
- **轮询机制**：每 5 秒检查一次，最多 192 次（约 16 分钟硬上限）
- **SSE 事件**：`task_started` → `task_running`（每条新 AI 消息触发）→ `task_completed` / `task_failed` / `task_timed_out`
- **上下文隔离**：每个子智能体运行在独立上下文中，不能看到主智能体或其他子智能体的上下文

---

## 9. 沙箱系统（Sandbox）详解

### 9.1 抽象接口

```python
class Sandbox(ABC):
    def execute_command(self, command: str) -> str: ...
    def read_file(self, path: str) -> str: ...
    def list_dir(self, path: str, max_depth=2) -> list[str]: ...
    def write_file(self, path: str, content: str, append: bool = False) -> None: ...
    def update_file(self, path: str, content: bytes) -> None: ...
```

### 9.2 三种执行模式

```mermaid
flowchart TD
    Config{"config.yaml\nsandbox.use"} -->|"src.sandbox.local:LocalSandboxProvider"| Local["本地沙箱\n直接在宿主机执行"]
    Config -->|"src.community.aio_sandbox:AioSandboxProvider"| Docker["Docker 沙箱\n隔离容器执行"]
    Config -->|"AioSandboxProvider\n+ provisioner_url"| K8s["K8s 沙箱\nProvisioner 管理的 Pod"]
```

### 9.3 虚拟路径映射

智能体看到的是统一的虚拟路径，底层自动映射到实际路径：

| 虚拟路径（智能体视角） | 实际路径（本地沙箱） |
|----------------------|---------------------|
| `/mnt/user-data/workspace/*` | `backend/.deer-flow/threads/{thread_id}/user-data/workspace/*` |
| `/mnt/user-data/uploads/*` | `backend/.deer-flow/threads/{thread_id}/user-data/uploads/*` |
| `/mnt/user-data/outputs/*` | `backend/.deer-flow/threads/{thread_id}/user-data/outputs/*` |
| `/mnt/skills/*` | `skills/*`（项目根目录） |

**路径映射实现分两层**：
1. **沙箱工具层**（`sandbox/tools.py`）：`replace_virtual_path()` 将 `/mnt/user-data/*` 映射到线程目录
2. **本地沙箱层**（`local/local_sandbox.py`）：`_resolve_path()` 将 `/mnt/skills` 映射到技能目录

**反向映射**：`_reverse_resolve_paths_in_output()` 将执行结果中的本地路径替换回虚拟路径，保持智能体看到的路径一致性。

### 9.4 沙箱生命周期

```mermaid
stateDiagram-v2
    [*] --> 未初始化
    未初始化 --> 延迟等待: SandboxMiddleware(lazy_init=True)
    延迟等待 --> 获取沙箱: 首次工具调用触发 ensure_sandbox_initialized()
    获取沙箱 --> 使用中: provider.acquire(thread_id)
    使用中 --> 使用中: 同一会话复用
    使用中 --> [*]: 进程关闭时 shutdown_sandbox_provider()
```

- **获取**：`SandboxProvider.acquire(thread_id)` — 本地沙箱是全局单例，Docker 沙箱按线程分配容器
- **使用**：所有工具共享同一个沙箱实例
- **释放**：本地沙箱的 `release()` 是空操作；仅在进程关闭时清理

### 9.5 沙箱工具集

| 工具 | 功能 |
|------|------|
| `bash` | 执行 shell 命令（`/bin/zsh`，600 秒超时） |
| `ls` | 列出目录内容（默认深度 2） |
| `read_file` | 读取文件（支持行范围） |
| `write_file` | 写入/追加文件 |
| `str_replace` | 文件内文本替换 |

所有工具执行前都会调用 `ensure_sandbox_initialized()` 确保沙箱就绪，然后进行路径映射。

---

## 10. 记忆系统（Memory）详解

### 10.1 架构

```mermaid
flowchart TD
    对话["对话消息"] -->|"MemoryMiddleware\n(after_agent)"| 过滤["过滤消息\n仅保留 Human + AI 文本"]
    过滤 --> 队列["MemoryUpdateQueue\n(防抖 30 秒)"]
    队列 -->|"定时器触发"| 更新器["MemoryUpdater\n(LLM 提取事实)"]
    更新器 --> LLM["LLM 模型"]
    LLM --> 解析["解析 JSON 结果"]
    解析 --> 存储["memory.json\n(原子写入)"]
    存储 -->|"注入系统提示"| 智能体["智能体系统提示\n<memory>..."]
```

### 10.2 记忆数据结构

```json
{
  "user": {
    "workContext": { "summary": "...", "shouldUpdate": true },
    "personalContext": { "summary": "...", "shouldUpdate": false },
    "topOfMind": { "summary": "...", "shouldUpdate": true }
  },
  "history": {
    "recentMonths": { "summary": "...", "shouldUpdate": true },
    "earlierContext": { "summary": "...", "shouldUpdate": false },
    "longTermBackground": { "summary": "...", "shouldUpdate": false }
  },
  "facts": [
    {
      "id": "uuid",
      "content": "用户偏好使用 Python",
      "category": "preference",
      "confidence": 0.9,
      "createdAt": "2026-02-19T...",
      "source": "thread-xxx"
    }
  ]
}
```

### 10.3 防抖更新机制

`MemoryUpdateQueue` 的工作方式：

1. **接收**：`add(thread_id, messages)` — 如果队列中已有相同 `thread_id` 的条目，替换为最新的
2. **防抖**：每次 add 重置 30 秒定时器
3. **处理**：定时器到期后，锁定队列，复制所有待处理条目，清空队列
4. **批量执行**：逐个调用 `MemoryUpdater.update_memory()`，每个间隔 0.5 秒（减少 API 限流）
5. **互斥**：处理期间不会启动新的处理；如果定时器在处理期间到期，会重新调度

### 10.4 事实提取

`MemoryUpdater` 使用 LLM 分析对话并提取结构化记忆：

- **用户上下文更新**：工作背景、个人背景、当前关注点
- **历史更新**：近期、早期、长期背景
- **新事实**：包含内容、分类（preference/knowledge/context/behavior/goal）、置信度
- **事实删除**：移除不再相关的旧事实
- **容量管理**：超出 `max_facts`（默认 100）时，按置信度排序保留前 N 个
- **置信度阈值**：仅存储置信度 ≥ 0.7 的事实

### 10.5 记忆注入

`format_memory_for_injection()` 将记忆格式化为系统提示：

- 输出 User Context（Work、Personal、Current Focus）和 History（Recent、Earlier）
- 使用 tiktoken 计算 Token 数，超出 `max_injection_tokens`（默认 2000）时截断
- **注意**：离散的 `facts` 不直接注入系统提示，仅注入用户/历史摘要

### 10.6 记忆配置

| 配置项 | 默认值 | 说明 |
|--------|-------|------|
| `enabled` | `true` | 是否启用记忆系统 |
| `storage_path` | `.deer-flow/memory.json` | 存储文件路径 |
| `debounce_seconds` | `30` | 防抖等待时间（1-300） |
| `model_name` | `null` | 用于记忆提取的模型（null = 默认模型） |
| `max_facts` | `100` | 最大事实存储数（10-500） |
| `fact_confidence_threshold` | `0.7` | 事实存储最低置信度（0.0-1.0） |
| `injection_enabled` | `true` | 是否注入系统提示 |
| `max_injection_tokens` | `2000` | 注入的最大 Token 数（100-8000） |

---

## 11. 工具系统（Tools）详解

### 11.1 工具加载流程

```mermaid
flowchart TD
    A["get_available_tools()"] --> B["① 配置工具\nconfig.yaml tools[]"]
    A --> C["② MCP 工具\nextensions_config.json mcpServers"]
    A --> D["③ 内置工具\npresent_files, ask_clarification"]
    A --> E["④ 条件工具"]

    B -->|"resolve_variable(tool.use)"| B1["bash, ls, read_file,\nwrite_file, str_replace,\nweb_search, web_fetch, image_search"]

    C -->|"get_cached_mcp_tools()"| C1["MCP 服务器提供的工具\n(GitHub, Filesystem 等)"]

    E -->|"subagent_enabled=True"| E1["task_tool"]
    E -->|"supports_vision=True"| E2["view_image_tool"]

    B1 --> F["合并: config + builtin + MCP"]
    C1 --> F
    D --> F
    E1 --> F
    E2 --> F
```

### 11.2 动态类加载（Reflection）

DeerFlow 使用反射系统动态加载工具和模型类：

```python
# resolve_variable("src.sandbox.tools:bash_tool", BaseTool)
# 1. 解析路径: module="src.sandbox.tools", name="bash_tool"
# 2. import_module("src.sandbox.tools")
# 3. getattr(module, "bash_tool")
# 4. isinstance 类型检查

# resolve_class("langchain_openai:ChatOpenAI", BaseChatModel)
# 同上，但返回类而非实例，并检查 issubclass
```

### 11.3 内置工具详情

| 工具 | 类型 | 说明 |
|------|------|------|
| `present_files` | 内置 | 将 `/mnt/user-data/outputs` 中的文件呈现给用户查看和下载 |
| `ask_clarification` | 内置 | 向用户提问（5 种类型），被 ClarificationMiddleware 拦截后终止执行 |
| `view_image` | 条件 | 读取图片并 base64 编码，由 ViewImageMiddleware 注入到后续请求中 |
| `task` | 条件 | 创建子智能体执行复杂任务 |
| `web_search` | 配置 | Tavily 网络搜索 |
| `web_fetch` | 配置 | Jina AI 网页抓取 |
| `image_search` | 配置 | DuckDuckGo 图片搜索 |
| `bash` | 配置（沙箱） | 执行 shell 命令 |
| `ls` | 配置（沙箱） | 列出目录 |
| `read_file` | 配置（沙箱） | 读取文件 |
| `write_file` | 配置（沙箱） | 写入文件 |
| `str_replace` | 配置（沙箱） | 文本替换 |

---

## 12. MCP 集成详解

### 12.1 连接流程

```mermaid
sequenceDiagram
    participant Config as extensions_config.json
    participant ExtConfig as ExtensionsConfig
    participant Client as MCPClient
    participant Cache as MCPCache
    participant Server as MCP 服务器

    Config->>ExtConfig: from_file() 加载配置
    ExtConfig->>ExtConfig: 解析 $ENV_VAR 占位符
    ExtConfig->>Client: get_enabled_mcp_servers()
    Client->>Client: build_servers_config()
    Client->>Server: MultiServerMCPClient 连接
    Note over Client,Server: 支持 stdio / sse / http 三种传输
    Server-->>Client: 工具发现
    Client-->>Cache: 缓存工具列表
    Cache-->>Cache: 基于文件 mtime 失效
```

### 12.2 MCP 服务器配置

```json
{
  "mcpServers": {
    "filesystem": {
      "enabled": true,
      "type": "stdio",
      "command": "npx",
      "args": ["@modelcontextprotocol/server-filesystem", "/path/to/files"]
    },
    "github": {
      "enabled": false,
      "type": "stdio",
      "command": "npx",
      "args": ["@modelcontextprotocol/server-github"],
      "env": { "GITHUB_TOKEN": "$GITHUB_TOKEN" }
    },
    "my-sse-server": {
      "enabled": false,
      "type": "sse",
      "url": "http://localhost:8080/sse"
    }
  }
}
```

### 12.3 缓存机制

`MCPCache` 通过比较配置文件的 `mtime` 来判断缓存是否过期：
- 配置文件修改 → 清除缓存 → 重新连接所有 MCP 服务器
- 未修改 → 直接返回缓存的工具列表
- 支持同步/异步调用场景

---

## 13. 模型工厂（Model Factory）详解

### 13.1 模型实例化流程

```mermaid
flowchart TD
    A["create_chat_model(name, thinking_enabled)"] --> B["从 AppConfig 获取 ModelConfig"]
    B --> C["resolve_class(config.use)\n例: langchain_openai:ChatOpenAI"]
    C --> D["构建 kwargs\n(model, api_key, temperature, max_tokens 等)"]
    D --> E{"thinking_enabled\n且 supports_thinking?"}
    E -->|"是"| F["合并 when_thinking_enabled 配置\n(extra_body.thinking 等)"]
    E -->|"否"| G["直接实例化"]
    F --> G
    G --> H["model_class(**kwargs)"]
```

### 13.2 模型配置示例

```yaml
models:
  - name: gpt-4
    display_name: GPT-4
    use: langchain_openai:ChatOpenAI    # 动态类路径
    model: gpt-4
    api_key: $OPENAI_API_KEY            # 环境变量引用
    max_tokens: 4096
    temperature: 0.7
    supports_vision: true               # 启用 view_image 工具
    supports_thinking: false
```

`ModelConfig` 使用 Pydantic 的 `extra="allow"` 配置，使得提供商特定的参数（如 `api_base`、`extra_body`）可以透传到 LLM 构造函数。

---

## 14. 配置系统详解

### 14.1 配置加载流程

```mermaid
flowchart TD
    A["config.yaml"] -->|"resolve_env_variables()\n$VAR → os.getenv()"| B["YAML 数据"]
    B --> C["load_title_config_from_dict()"]
    B --> D["load_summarization_config_from_dict()"]
    B --> E["load_memory_config_from_dict()"]
    B --> F["ExtensionsConfig.from_file()\nextensions_config.json"]
    C --> G["AppConfig.model_validate()"]
    D --> G
    E --> G
    F --> G
    G --> H["AppConfig 单例\n(get_app_config())"]

    H --> H1["models: list[ModelConfig]"]
    H --> H2["sandbox: SandboxConfig"]
    H --> H3["tools: list[ToolConfig]"]
    H --> H4["skills: SkillsConfig"]
    H --> H5["extensions: ExtensionsConfig"]
    H --> H6["memory: MemoryConfig"]
    H --> H7["summarization: SummarizationConfig"]
    H --> H8["title: TitleConfig"]
```

### 14.2 配置文件优先级

**config.yaml 查找顺序**：
1. 函数参数 `config_path`
2. 环境变量 `DEER_FLOW_CONFIG_PATH`
3. 当前工作目录下的 `config.yaml`
4. 上级目录的 `config.yaml`

**extensions_config.json 查找顺序**：
1. 函数参数 `config_path`
2. 环境变量 `DEER_FLOW_EXTENSIONS_CONFIG_PATH`
3. 当前工作目录或上级目录的 `extensions_config.json`
4. 回退到 `mcp_config.json`

---

## 15. 前端架构详解

### 15.1 路由结构

| 路由 | 页面 | 功能 |
|------|------|------|
| `/` | `app/page.tsx` | 落地页（Hero、功能介绍、页脚） |
| `/workspace/chats` | `app/workspace/chats/page.tsx` | 会话列表（搜索） |
| `/workspace/chats/new` | `app/workspace/chats/[thread_id]/page.tsx` | 新建会话 |
| `/workspace/chats/[thread_id]` | 同上 | 已有会话页面 |

### 15.2 核心组件

| 组件 | 位置 | 职责 |
|------|------|------|
| `MessageList` | `workspace/messages/` | 渲染分组消息、流式骨架、加载指示器 |
| `InputBox` | `workspace/` | 输入框，含模型选择器、模式选择器、文件附件 |
| `ArtifactFileList` / `ArtifactFileDetail` | `workspace/artifacts/` | 侧边栏展示智能体产出文件 |
| `SubtaskCard` | `workspace/messages/` | 显示子智能体执行进度 |
| `TodoList` | `workspace/` | 计划模式任务列表 |
| `MarkdownContent` | `workspace/messages/` | 富文本渲染（KaTeX、代码高亮、引用） |
| `WorkspaceSidebar` | `workspace/` | 会话列表导航、设置 |
| Settings 对话框 | `workspace/settings/` | 外观、记忆、技能、工具、通知、关于 |

### 15.3 状态管理

| 类型 | 方案 | 场景 |
|------|------|------|
| `服务端状态` | TanStack React Query | 会话列表、模型列表、技能列表、MCP 配置、记忆数据、上传文件、产出文件 |
| `流式状态` | LangGraph `useStream` | `useThreadStream` 处理智能体流式响应 |
| `本地设置` | localStorage | `deerflow.local-settings` 存储用户偏好 |
| `产出文件 UI` | React Context | 产出文件面板状态 |
| `子任务进度` | React Context | 子智能体执行进度追踪 |

### 15.4 与后端的通信

**两条通信路径**：

1. **LangGraph SDK**（智能体交互）
   - 单例客户端：`getAPIClient()` → `@langchain/langgraph-sdk` 的 `Client`
   - 基础 URL：`window.location.origin/api/langgraph`（通过 Nginx 代理）
   - 用于：会话流式传输、搜索、创建、删除、重命名、提交消息
   - SSE 事件中包含 `task_running` 事件用于子智能体进度更新

2. **Gateway REST API**（非智能体操作）
   - 基础 URL：`window.location.origin/api`（通过 Nginx 代理）
   - 用于：模型列表、技能管理、记忆查询、MCP 配置、文件上传/下载、产出文件服务

---

## 16. Docker 部署详解

### 16.1 服务组成

Docker 开发环境包含 5 个服务：

| 服务 | 容器名 | 端口 | 功能 |
|------|--------|------|------|
| `nginx` | deer-flow-nginx | 2026（暴露） | 统一反向代理 |
| `frontend` | deer-flow-frontend | 3000（内部） | Next.js 开发服务器 |
| `gateway` | deer-flow-gateway | 8001（内部） | FastAPI 网关 |
| `langgraph` | deer-flow-langgraph | 2024（内部） | LangGraph 智能体服务 |
| `provisioner` | deer-flow-provisioner | 8002（内部） | K8s 沙箱 Pod 管理器 |

### 16.2 Nginx 路由规则

| 路由 | 目标 | 说明 |
|------|------|------|
| `/api/langgraph/*` | LangGraph :2024 | 去除前缀，支持 SSE 流式 |
| `/api/models`、`/api/memory`、`/api/mcp`、`/api/skills` | Gateway :8001 | REST API |
| `/api/threads/*/artifacts` | Gateway :8001 | 文件服务 |
| `/api/threads/*/uploads` | Gateway :8001 | 文件上传（100MB 限制） |
| `/api/sandboxes` | Provisioner :8002 | 沙箱管理 |
| `/` | Frontend :3000 | 前端页面 + WebSocket HMR |

---

## 17. 启动与运行

### 前置条件

- Node.js 22+、pnpm、uv、nginx
- Docker（可选，用于容器沙箱）

### 快速启动

```bash
# 1. 克隆项目
git clone https://github.com/bytedance/deer-flow.git && cd deer-flow

# 2. 创建本地配置
make config

# 3. 编辑配置
#    config.yaml: 配置 LLM 模型
#    .env: 配置 API 密钥

# 4. 方式 A — Docker（推荐）
make docker-init && make docker-start

# 4. 方式 B — 本地开发
make check && make install && make dev

# 5. 访问应用
open http://localhost:2026
```

### 常用 Make 命令

| 命令 | 说明 |
|------|------|
| `make check` | 检查所有依赖是否安装 |
| `make config` | 复制示例配置文件 |
| `make install` | 安装前后端依赖 |
| `make dev` | 本地启动所有服务 |
| `make stop` | 停止所有服务 |
| `make docker-init` | 拉取沙箱镜像 |
| `make docker-start` | Docker 环境启动 |
| `make docker-stop` | Docker 环境停止 |

### 环境变量

| 变量 | 必需 | 说明 |
|------|------|------|
| `TAVILY_API_KEY` | 是 | Tavily 网络搜索 |
| `JINA_API_KEY` | 是 | Jina AI 网页抓取 |
| `OPENAI_API_KEY` | 可选 | OpenAI API |
| `DEEPSEEK_API_KEY` | 可选 | DeepSeek API |
| `GEMINI_API_KEY` | 可选 | Google Gemini |
| `VOLCENGINE_API_KEY` | 可选 | 火山引擎（豆包） |
