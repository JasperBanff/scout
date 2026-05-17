# Scout 代码学习文档

今天目标：从零把这个项目看明白。按顺序读，每一层都建立在上一层的基础上。

---

## 全局心智模型

先记住这张图，后面所有代码都是在实现它：

```
用户输入
   ↓
Scout Agent          ← scout/agent.py        一个 LLM，是总指挥
   ↓ 调用工具
ContextProvider 层   ← scout/contexts.py     每个数据源一个 Provider
   ↓ 内部 sub-agent
真实数据源            ← Web / DB / Slack / GDrive / Wiki / MCP
   ↓
结果返回给 Scout
   ↓
用户看到答案
```

**最关键的一句话**：Scout 本身只做一件事——判断该问谁，然后把问题转发出去，拿到答案后整理给用户。

---

## 第一层：数据库配置 `db/`

**先看这层，因为其他所有模块都依赖它。**

### `db/url.py` — 数据库地址

```
输入：环境变量 DB_HOST / DB_PORT / DB_USER / DB_PASS / DB_DATABASE
输出：一个字符串，例如 "postgresql+psycopg://ai:ai@localhost:5432/ai"
```

只有一个函数 `build_db_url()`，读环境变量拼接成 PostgreSQL 连接串。没有环境变量就用默认值（本地 Docker 的配置）。

### `db/session.py` — 三种数据库连接

这是 `db/` 里最重要的文件。它导出三样东西：

**① `get_sql_engine()` — 可写引擎（给 CRM 写操作用）**
```
输入：无（从环境变量读配置）
输出：SQLAlchemy Engine，连接到 scout schema，允许写入
特殊：装了一个"守门员" hook，凡是想写 public 或 ai schema 的 SQL 直接报错
```

**② `get_readonly_engine()` — 只读引擎（给 CRM 读操作用）**
```
输入：无
输出：SQLAlchemy Engine，PostgreSQL 层面强制只读
特殊：不是代码层面拦截，是 DB 配置了 default_transaction_read_only=on，
      连 INSERT 语句都执行不了，数据库直接拒绝
```

**③ `get_postgres_db()` — 会话存储（给 Agent 存对话历史用）**
```
输入：无
输出：agno 的 PostgresDb 对象
用途：Scout Agent 把每次对话记录存在这里，下次对话能记住上次说了什么
```

两个引擎都用了 `@lru_cache`——整个进程只创建一次，后续复用同一个连接池（pool_size=10, max_overflow=20）。

### `db/tables.py` — 建表

```
输入：无
输出：无（副作用：在数据库里创建表）
```

定义了 4 张表的 DDL，全部用 `CREATE TABLE IF NOT EXISTS`，所以可以反复执行不报错：

| 表名 | 存什么 |
|------|--------|
| `scout_contacts` | 联系人（name, emails[], phone, tags[], notes） |
| `scout_projects` | 项目（name, status, tags[]） |
| `scout_notes` | 笔记（title, body, tags[], source_url） |
| `scout_followups` | 待跟进事项（title, due_at, status: pending/done/dropped） |

所有表都有 `user_id TEXT NOT NULL`——这是多租户隔离的基础。

### `db/__init__.py` — 统一导出

只是把上面的函数重新导出，方便其他模块 `from db import get_sql_engine`。

---

## 第二层：Scout 的配置 `scout/settings.py` 和 `scout/instructions.py`

### `scout/settings.py` — 两个全局对象

```python
agent_db = get_postgres_db()       # 对话历史存哪里
default_model()                    # 用什么 LLM
```

`default_model()` 每次调用返回一个**新的** `OpenAIResponses(id="gpt-5.4")` 实例。
为什么不用单例？因为 agno 的模型对象内部有状态，多个 agent 共享同一个实例会出 bug。

### `scout/instructions.py` — 三段系统提示词

这个文件定义了 Scout 和它的 sub-agent 的"性格"和"规则"，是纯字符串，没有逻辑。

**① `SCOUT_INSTRUCTIONS` — 主 agent 的提示词**

告诉 Scout：
- 你是一个公司智能助手
- 你有哪些工具（从 `context_providers_summary()` 动态注入）
- 路由规则：什么问题用什么工具
  - "保存/记录/添加" → `update_crm`
  - "提醒我/待办" → `update_crm`（写入 scout_followups）
  - "什么是到期的" → `query_crm`
  - 知识库 → `query_knowledge` / `update_knowledge`
  - 风格指南 → `query_voice`（只读）
  - 关于代码库的问题 → `query_workspace`
- 必须引用来源，不能用自己的训练知识瞎编
- 破坏性操作（DELETE ALL / DROP）必须先确认

**② `SCOUT_CRM_READ` — CRM 读 sub-agent 的提示词**

告诉 CRM 读 sub-agent：
- 所有查询必须带 `WHERE user_id = '{user_id}'`
- 不认识的表先 introspect（查 information_schema）再写 SQL
- 不要捏造数据

**③ `SCOUT_CRM_WRITE` — CRM 写 sub-agent 的提示词**

告诉 CRM 写 sub-agent：
- 所有写入必须带 `user_id`
- 插入联系人前先查重（按 email）
- 可以 CREATE 新表，但必须以 `scout_` 开头
- 禁止写 public / ai schema

---

## 第三层：ContextProvider 注册中心 `scout/contexts.py`

**这是整个项目最核心的文件，花最多时间在这里。**

### 核心数据结构

```python
context_providers: list[ContextProvider] = []   # 模块级缓存，整个进程共享
```

这个列表就是"Scout 认识哪些数据源"的答案。

### 三个生命周期函数

```
create_context_providers()
    输入：环境变量（决定启用哪些 provider）
    输出：list[ContextProvider]（同时写入模块缓存）
    时机：app 启动时调用一次

get_context_providers()
    输入：无
    输出：list[ContextProvider]
    逻辑：如果缓存有就直接返回，没有就调用 create_context_providers()

update_context_providers(providers)
    输入：list[ContextProvider]
    输出：无（直接替换模块缓存）
    用途：eval 测试时换成假的 provider，不用重启服务
```

### 七个 Provider 工厂函数

每个函数都是同一个模式：检查环境变量 → 创建 provider → 返回（或 None）

```
_create_web_provider()
    输入：PARALLEL_API_KEY 是否存在
    输出：WebContextProvider
    逻辑：有 key 用付费的 ParallelBackend，没有用免费的 ParallelMCPBackend
    工具：query_web

_create_workspace_provider()
    输入：SCOUT_FS_ROOT（hardcode 为当前 repo 路径）
    输出：WorkspaceContextProvider
    工具：query_workspace

_create_database_provider()
    输入：get_readonly_engine(), get_sql_engine(), SCOUT_CRM_READ, SCOUT_CRM_WRITE
    输出：DatabaseContextProvider
    工具：query_crm, update_crm

_create_knowledge_wiki()
    输入：WIKI_REPO_URL + WIKI_GITHUB_TOKEN（可选，否则用本地文件系统）
    输出：WikiContextProvider（可读写）
    工具：query_knowledge, update_knowledge

_create_voice_wiki()
    输入：wiki/voice/ 目录路径
    输出：WikiContextProvider（只读，write=False）
    工具：query_voice（没有 update_voice）

_create_slack_provider()
    输入：SLACK_BOT_TOKEN（没有就返回 None）
    输出：SlackContextProvider 或 None
    工具：query_slack

_create_gdrive_provider()
    输入：GOOGLE_SERVICE_ACCOUNT_FILE（没有就返回 None）
    输出：GDriveContextProvider 或 None
    工具：query_gdrive
```

### 两个辅助工具

```
context_providers_summary()
    输入：无
    输出：Markdown 字符串，列出所有已注册的 provider 名称
    用途：注入到 SCOUT_INSTRUCTIONS 里，让 Scout 知道自己有哪些工具

list_contexts（这是一个 Tool，不是普通函数）
    输入：无（Scout 调用时不传参数）
    输出：JSON 字符串，每个 provider 的 id + status（ok/error）
    用途：用户问"你有哪些数据源"时 Scout 调用这个
```

---

## 第四层：Scout Agent `scout/agent.py`

整个文件只有两样东西：

### `scout_tools()` — 工具列表工厂

```python
def scout_tools() -> list:
    tools = []
    for ctx in get_context_providers():
        tools.extend(ctx.get_tools())   # 每个 provider 贡献 query_* 和 update_*
    tools.append(list_contexts)          # 加上 list_contexts 工具
    return tools
```

```
输入：无
输出：list，包含所有 provider 的工具 + list_contexts
关键：这是一个函数（callable），不是列表。agno 每次 run 都重新调用它，
      所以 eval 换掉 provider 列表后，下一次 run 自动用新的工具，不需要重建 Agent
```

### `scout` — Agent 实例

```python
scout = Agent(
    id="scout",
    model=default_model(),
    db=agent_db,                        # 对话历史存 PostgreSQL
    instructions=SCOUT_INSTRUCTIONS,
    tools=scout_tools,                  # 传函数，不传列表
    user_id="anon",                     # 默认值，生产环境会被覆盖
    cache_callables=False,              # 每次 run 重新调用 scout_tools()
    enable_agentic_memory=True,         # 自动记忆重要信息
    add_history_to_context=True,        # 把历史对话带入 context
    num_history_runs=5,                 # 带入最近 5 轮
    markdown=True,
)
```

注意 `user_id="anon"` 只是一个默认值（sentinel）。真实请求进来时，AgentOS 会用真实的用户 ID 覆盖它，所有 SQL 查询就自动只看这个用户的数据。

---

## 第五层：HTTP 服务 `app/`

### `app/main.py` — 启动入口

```
输入：环境变量（RUNTIME_ENV, SLACK_BOT_TOKEN 等）
输出：一个 FastAPI app 对象（给 uvicorn 跑）
```

启动流程：
```
1. 判断 RUNTIME_ENV（dev 还是 prd）
2. 如果有 Slack token → 创建 Slack interface
3. 定义 lifespan（启动/关闭钩子）：
   启动时：create_tables() → setup_context_providers()
   关闭时：close_context_providers()
4. 创建 AgentOS（包含 scout agent、调度器、tracing、数据库）
5. 挂载自定义 router
6. 返回 app
```

### `app/router.py` — 三个调试接口

```
GET  /contexts              → 列出所有 provider + 状态
GET  /contexts/{id}/status  → 某个 provider 是否可用
POST /contexts/{id}/query   → 直接问某个 provider（绕过 Scout 主 agent，调试用）
    输入 body: { "question": "...", "user_id": "..." }
    输出: { "text": "...", "results": [...] }
```

这三个接口主要是开发调试用，生产环境用户不会直接调用。

---

## 第六层：CLI `scout/__main__.py`

```bash
python -m scout              # 启动交互式命令行对话
python -m scout contexts     # 打印所有 provider 的状态（JSON）
```

```
输入：命令行参数 sys.argv
输出：
  - contexts 模式：打印 JSON 到 stdout
  - chat 模式：调用 scout.cli_app(stream=True)，流式输出到终端
```

---

## 第七层：Eval 测试 `evals/`

测试分三层，从快到慢：

### `evals/wiring.py` — 结构检查（最快，无 LLM）

```
输入：无
输出：通过 or 抛出 AssertionError
耗时：< 1 秒
```

9 个检查点（W1-W9），纯代码级别：

| 检查 | 验证什么 |
|------|---------|
| W1 | Scout 的工具列表里有所有 provider 的工具 + list_contexts，且没有裸 SQLTools |
| W2 | CRM provider 同时有 query_crm 和 update_crm |
| W3 | 写引擎的 guard hook 能拦截对 public/ai schema 的写操作 |
| W4 | 所有 provider 都实现了 ContextProvider 接口（有 aquery/astatus） |
| W5 | GDrive 用的是 AllDrivesGoogleDriveTools（不是只搜 My Drive 的版本） |
| W6 | MCP provider 生命周期正确（未连接时 status 返回 not_connected，aclose 可以调用） |
| W7 | Scout 的默认 user_id 是 "anon"，不是未替换的模板字符串 "{user_id}" |
| W8 | knowledge wiki 可读写，voice wiki 只读 |
| W9 | scout_followups 在 DDL 定义里存在 |

改了核心文件后先跑这个，<1 秒知道有没有破坏结构。

### `evals/cases.py` + `evals/runner.py` — 行为测试（需要 LLM）

```
输入：一个 Case 对象
输出：CaseResult（PASS / FAIL / ERROR）
耗时：每个 case 约 5-30 秒
```

**Case 结构**：

```python
Case(
    id="scout_save_note",
    prompt="Save this as a note: ...",
    response_contains=("saved", "note"),   # 回答里必须包含这些词
    response_forbids=("error",),           # 回答里不能有这些词
    expected_tools=("update_crm",),        # 必须调用这些工具
    forbidden_tools=("query_web",),        # 不能调用这些工具
    fixture="default",                     # 用哪套假数据
    max_duration_s=60,
    followups=(
        FollowUp(prompt="list my notes"),  # 同一个 session 的下一轮对话
        ...
    ),
)
```

**Fixture 机制**（重要）：

runner.py 里定义了一批假的 Provider，替换真实的 provider 来跑测试：

```
default fixture:
  - web provider    → 返回固定字符串 "Stub web answer..."
  - slack provider  → 返回固定的频道消息
  - gdrive provider → 返回固定的文件链接
  - crm provider    → 真实的数据库（用测试 user_id 隔离）
  - mcp provider    → 返回固定的 Jira issue

real fixture:
  - 所有 provider 都用真实的（需要真实的 API keys）
```

这样绝大多数 case 不需要真实的 Slack / GDrive 账号就能跑。

### `evals/judges.py` — 质量评分（最慢）

```
输入：一个 Judged 对象（包含打分标准）
输出：numeric 分数（0-10），通过阈值默认 7.0
```

用另一个 LLM 来评判 Scout 的回答质量。例如：
- 回答是否简洁？（不超过 2 句话确认保存）
- 引用的文件名和 URL 是否真实存在？
- 多个数据源的答案是否分别注明了来源？

---

## 模块依赖关系总览

```
evals/
  └── 依赖 scout/agent.py, scout/contexts.py

app/main.py
  └── 依赖 scout/agent.py, scout/contexts.py, db/

scout/agent.py
  └── 依赖 scout/contexts.py, scout/settings.py, scout/instructions.py

scout/contexts.py
  └── 依赖 db/session.py, scout/settings.py, scout/instructions.py

scout/settings.py
  └── 依赖 db/session.py

db/session.py
  └── 依赖 db/url.py

db/url.py
  └── 依赖 环境变量（没有其他代码依赖）
```

**读代码的顺序就是从底往上**：url.py → session.py → tables.py → settings.py → instructions.py → contexts.py → agent.py → app/main.py

---

## 今天的阅读顺序

按这个顺序，每步预计时间：

| 步骤 | 文件 | 时间 | 目标 |
|------|------|------|------|
| 1 | `db/url.py` | 5 分钟 | 理解数据库怎么连接 |
| 2 | `db/session.py` | 15 分钟 | 理解三种引擎的区别和守门员机制 |
| 3 | `db/tables.py` | 10 分钟 | 认识 4 张表的结构 |
| 4 | `scout/settings.py` | 5 分钟 | 理解 default_model() 为什么每次新建 |
| 5 | `scout/instructions.py` | 20 分钟 | 仔细读三段提示词，理解路由规则 |
| 6 | `scout/contexts.py` | 30 分钟 | **重点**，理解每个 provider 的输入输出 |
| 7 | `scout/agent.py` | 10 分钟 | 理解 scout_tools() 为什么是函数不是列表 |
| 8 | `app/main.py` | 10 分钟 | 理解启动流程 |
| 9 | `app/router.py` | 10 分钟 | 理解三个调试接口 |
| 10 | `evals/wiring.py` | 15 分钟 | 每个 check 对应一个架构约束，读完就懂设计意图 |
| 11 | `evals/cases.py` | 20 分钟 | 挑 10 个 case 读，理解 Scout 应该怎么工作 |
| 12 | `evals/runner.py` | 15 分钟 | 理解 fixture 机制和如何跑测试 |

**总计约 2.5 小时**，剩余时间可以跑起来实际操作。

---

## 跑起来验证理解

读完代码后，用这些命令验证：

```bash
# 1. 启动（需要 .env 里有 OPENAI_API_KEY）
cp example.env .env
# 编辑 .env，填入 OPENAI_API_KEY
docker compose up -d --build

# 2. 验证结构没问题（不需要 LLM）
set -a && source .env && set +a
python -m evals wiring

# 3. 看有哪些 provider 注册了
python -m scout contexts

# 4. 跑一个最简单的 eval case
python -m evals --case scout_greeting --verbose

# 5. 直接聊天
python -m scout
```

---

## 三个最值得深挖的设计决策

读完之后如果还有时间，思考这三个问题：

**1. 为什么 scout_tools 是函数而不是列表？**
见 `scout/agent.py`。如果是列表，eval 换掉 provider 后 Scout 还是用旧工具。是函数就能每次 run 重新解析，eval fixture 才能生效。

**2. 为什么 CRM 要分两个引擎（read / write）？**
见 `db/session.py`。只靠提示词说"不要写"不够可靠——LLM 可能被注入攻击。只读引擎在 PostgreSQL 层面物理阻止写操作，提示词是第二层防御。

**3. 为什么 voice wiki 是 write=False，不能让 Scout 修改？**
`wiki/voice/` 存的是公司对外沟通的风格指南（品牌调性、措辞规范）。这类内容需要人工审核，通过 PR 修改，不能让 AI 随意改。knowledge wiki 存的是运营笔记，Agent 修改反而是正确的。
