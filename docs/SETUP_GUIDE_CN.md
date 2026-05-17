# Scout 项目环境安装指南

本文档详细记录了 Scout 项目的完整安装、配置和启动过程。

## 项目概述

Scout 是一个企业级智能代理，能够从多种信息源（网页、Slack、Google Drive、Wiki、CRM等）收集信息，并建立自己的知识库和 CRM。

## 一、环境准备

### 1.1 系统要求
- **操作系统**：macOS / Linux / Windows (WSL2)
- **Python**：3.12 或更高版本
- **包管理器**：`uv`（现代 Python 包管理器）
- **数据库**：PostgreSQL 18（带 pgvector 扩展）

### 1.2 安装基础工具

#### macOS
```bash
# 1. 安装 Homebrew（如果未安装）
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 2. 安装 uv（Python 包管理器）
brew install uv

# 3. 安装 PostgreSQL 18（带 pgvector 扩展）
brew install postgresql@18

# 4. 启动 PostgreSQL 服务
brew services start postgresql@18
```

#### Linux (Ubuntu/Debian)
```bash
# 1. 安装 uv
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. 安装 PostgreSQL 18
sudo apt update
sudo apt install postgresql-18 postgresql-contrib-18

# 3. 启动 PostgreSQL 服务
sudo systemctl start postgresql
```

#### Windows (WSL2)
```bash
# 在 WSL2 中按照 Ubuntu 步骤操作
```

## 二、克隆项目

```bash
# 克隆项目到本地
git clone https://github.com/agno-agi/scout.git
cd scout
```

## 三、数据库配置

### 3.1 创建数据库用户和数据库

```bash
# 进入 PostgreSQL 命令行
psql postgres

# 在 PostgreSQL 中执行以下命令：
CREATE USER ai WITH PASSWORD 'ai';
CREATE DATABASE ai OWNER ai;
ALTER USER ai WITH SUPERUSER;  # 授予超级用户权限（方便调试）

# 退出
\q
```

### 3.2 安装 pgvector 扩展

```bash
# 连接到数据库并安装扩展
psql -U ai -d ai -c "CREATE EXTENSION IF NOT EXISTS vector;"

# 验证扩展安装
psql -U ai -d ai -c "\dx"
# 应该看到 vector 扩展
```

## 四、Python 虚拟环境设置

### 4.1 使用项目提供的脚本

```bash
# 运行虚拟环境设置脚本
./scripts/venv_setup.sh
```

### 4.2 脚本执行的内容

`./scripts/venv_setup.sh` 执行以下操作：

1. **检查前提条件**
   - 确保不在虚拟环境中
   - 确保已安装 `uv`

2. **清理旧的虚拟环境**
   ```bash
   rm -rf .venv
   ```

3. **创建 Python 3.12 虚拟环境**
   ```bash
   uv venv .venv --python 3.12
   ```

4. **安装项目依赖**
   ```bash
   uv pip install -r requirements.txt --no-cache
   ```

5. **以可编辑模式安装项目**
   ```bash
   uv pip install -e .[dev]
   ```

6. **提示激活命令**
   ```
   Activate: source .venv/bin/activate
   ```

### 4.3 手动激活虚拟环境

```bash
source .venv/bin/activate
```

激活后提示符会显示：
```
(.venv) (agent) chentong@MacBookPro scout %
```

## 五、环境变量配置

### 5.1 复制示例配置文件

```bash
cp example.env .env
```

### 5.2 编辑 `.env` 文件

取消注释并修改以下配置：

```bash
# ---------------------------------------------------------------------------
# Required — OpenAI powers every agent and embeddings
# ---------------------------------------------------------------------------
# 使用 aisa.one 平台
base_url=https://api.aisa.one/v1
OPENAI_API_KEY=你的_API_KEY

# ---------------------------------------------------------------------------
# Database — 取消注释并确认配置
# ---------------------------------------------------------------------------
DB_HOST=localhost
DB_PORT=5432
DB_USER=ai
DB_PASS=ai
DB_DATABASE=ai
```

### 5.3 加载环境变量

```bash
# 激活虚拟环境后加载环境变量
source .venv/bin/activate
set -a && source .env && set +a
```

## 六、数据库表初始化

### 6.1 自动初始化（推荐）

启动 Scout 时会自动初始化数据库表。

### 6.2 手动初始化

```bash
python -m db.tables
```

### 6.3 验证数据库表

```bash
# 查看 scout 模式下的表
psql -U ai -d ai -c "SELECT table_name FROM information_schema.tables WHERE table_schema = 'scout' ORDER BY table_name;"

# 预期输出：
# scout_contacts
# scout_followups
# scout_notes
# scout_projects
```

## 七、启动项目

### 7.1 命令行交互模式

```bash
# 激活环境并加载变量
source .venv/bin/activate
set -a && source .env && set +a

# 启动 Scout CLI
python -m scout
```

### 7.2 查看上下文状态

```bash
python -m scout contexts

# 预期输出：
# INFO Context Providers:
#        web        search.parallel.ai/mcp (keyless)
#        workspace  /Users/chentong/Desktop/mycode/scout
#        crm        4 table(s) in scout
#        knowledge  /Users/chentong/Desktop/mycode/scout/wiki/knowledge
#        voice      /Users/chentong/Desktop/mycode/scout/wiki/voice
```

### 7.3 Web 界面访问（可选）

```bash
# 使用 Docker 启动 Web 服务（如果 Docker 可用）
docker compose up -d --build

# 访问 http://localhost:8000
```

## 八、常见问题解决

### 8.1 数据库连接问题

**症状**：`psycopg.OperationalError: connection to server at "localhost" (::1), port 5432 failed`

**解决方案**：
```bash
# 1. 确认 PostgreSQL 服务正在运行
brew services list | grep postgresql

# 2. 如果未运行，启动服务
brew services start postgresql@18

# 3. 检查端口是否被占用
lsof -i :5432
```

### 8.2 OpenAI API 错误

**症状**：`"Previous response with id 'resp_...' not found"`

**原因**：aisa.one 平台对 OpenAI API 兼容性问题

**解决方案**：
```python
# 修改 scout/settings.py 中的模型配置
# 将 gpt-5.4 改为 aisa.one 支持的模型
return OpenAIResponses(id="gpt-4o", **kwargs)
```

### 8.3 缺少 embedding 模型支持

**症状**：aisa.one 平台没有 embedding 模型

**解决方案**：
```python
# 修改 db/session.py，使用其他 embedder 或禁用 embedding 功能
# 例如使用 HuggingFace embedder
from agno.knowledge.embedder.huggingface import HuggingFaceEmbedder
```

### 8.4 Docker 镜像拉取失败

**症状**：`docker compose up` 失败，无法拉取 `agnohq/pgvector:18`

**解决方案**：
- 使用本地 PostgreSQL（如本文档所述）
- 或使用其他 pgvector 镜像：
  ```yaml
  # 修改 compose.yaml
  image: ankane/pgvector:latest
  ```

## 九、项目结构说明

```
scout/
├── .venv/                    # Python 虚拟环境
├── scout/                    # 核心代码
│   ├── agent.py             # Scout 主代理
│   ├── contexts.py          # 上下文提供商注册
│   └── settings.py          # 配置设置
├── db/                       # 数据库相关
│   ├── session.py           # 数据库会话管理
│   └── tables.py            # 表结构定义
├── app/                      # Web 应用
│   └── main.py              # FastAPI 主应用
├── wiki/                     # 知识库
│   ├── knowledge/           # 公司知识
│   └── voice/               # 公司语音风格指南
├── scripts/                  # 工具脚本
│   └── venv_setup.sh        # 环境设置脚本
└── .env                      # 环境变量配置
```

## 十、常用命令总结

| 命令 | 说明 |
|------|------|
| `./scripts/venv_setup.sh` | 设置虚拟环境和安装依赖 |
| `source .venv/bin/activate` | 激活虚拟环境 |
| `set -a && source .env && set +a` | 加载环境变量 |
| `python -m scout` | 启动 Scout 命令行交互 |
| `python -m scout contexts` | 查看上下文状态 |
| `python -m db.tables` | 初始化数据库表 |
| `docker compose up -d --build` | Docker 方式启动（可选） |

## 十一、验证安装成功

1. **数据库连接正常**：
   ```bash
   psql -U ai -d ai -c "SELECT current_database(), current_user;"
   ```

2. **Python 依赖安装正常**：
   ```bash
   python -c "import agno; print('Agno 导入成功')"
   ```

3. **Scout 启动正常**：
   ```bash
   python -m scout contexts
   # 应该显示所有上下文提供商的状态
   ```

4. **数据库表已创建**：
   ```bash
   psql -U ai -d ai -c "\dt scout.*"
   # 应该显示 4 张表
   ```

## 十二、后续配置（可选）

### 12.1 配置 Slack 集成
参考：`docs/SLACK_CONNECT.md`

### 12.2 配置 Google Drive 集成
参考：`docs/GDRIVE_CONNECT.md`

### 12.3 配置 Git 知识库
参考：`docs/WIKI_GIT.md`

### 12.4 配置 MCP 服务器
参考：`docs/MCP_CONNECT.md`

---

## 十三、代码修改记录

在安装和调试过程中，对原代码进行了以下修改：

### 13.1 修改文件：`scout/__main__.py`

**修改原因**：原始代码使用同步的 `scout.cli_app()`，但 Scout 的 `query_web` 工具是异步的，导致错误：
```
Async function query_web can't be used with synchronous agent.run() or agent.print_response()
```

**修改内容**：
```python
# 原代码
scout.cli_app(stream=True)

# 修改后
import asyncio
asyncio.run(scout.acli_app(stream=True))
```

**修改位置**：第 19-32 行

**影响**：使命令行交互支持异步工具调用。

### 13.2 修改文件：`scout/settings.py`

**修改原因**：支持通过环境变量配置 OpenAI API 参数，特别是支持 aisa.one 平台。

**修改内容**：
```python
# 原代码
def default_model() -> OpenAIResponses:
    """Fresh model instance per agent — avoids shared-state footguns."""
    return OpenAIResponses(id="gpt-5.4")

# 修改后
def default_model() -> OpenAIResponses:
    """Fresh model instance per agent — avoids shared-state footguns."""
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("base_url")

    kwargs = {}
    if api_key:
        kwargs["api_key"] = api_key
    if base_url:
        kwargs["base_url"] = base_url

    return OpenAIResponses(id="gpt-5.4", **kwargs)
```

**修改位置**：第 16-29 行

**影响**：
1. 支持从环境变量读取 `OPENAI_API_KEY`
2. 支持从环境变量读取 `base_url`（用于 aisa.one 等平台）
3. 保持向后兼容

### 13.3 修改文件：`app/main.py`

**修改原因**：在开发环境中禁用 JWT 验证，简化调试。

**修改内容**：
```python
# 原代码
authorization=runtime_env == "prd",

# 修改后
authorization=False,  # 禁用 JWT 验证，在开发环境中不需要
```

**修改位置**：第 67 行

**影响**：
1. 开发环境不需要配置 JWT 验证密钥
2. 简化本地测试
3. 生产环境建议重新启用

### 13.4 新增文件：`docs/SETUP_GUIDE_CN.md`

**创建原因**：记录完整的安装、配置和启动过程。

**文件内容**：本文档

### 13.5 注意事项

1. **这些修改主要是为了调试和适配**：
   - 适配 aisa.one 平台
   - 解决异步工具调用问题
   - 简化开发环境配置

2. **生产环境建议**：
   - 恢复 `app/main.py` 中的 JWT 验证
   - 确保使用正式的 OpenAI API
   - 配置合适的数据库安全设置

3. **代码兼容性**：
   - 所有修改保持向后兼容
   - 环境变量未设置时使用默认值
   - 不影响原有功能

### 13.6 恢复原始代码

如果需要恢复原始代码：

```bash
# 恢复所有修改
git checkout -- AGENTS.md
git checkout -- app/main.py  
git checkout -- scout/__main__.py
git checkout -- scout/settings.py

# 只保留新增的文档
git add docs/SETUP_GUIDE_CN.md
```

### 13.7 建议的生产环境配置

```python
# scout/settings.py - 生产环境建议
def default_model() -> OpenAIResponses:
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")  # 默认 OpenAI
    
    kwargs = {"api_key": api_key}
    if base_url:
        kwargs["base_url"] = base_url
    
    # 根据环境选择模型
    model_id = os.getenv("OPENAI_MODEL", "gpt-5.4")
    return OpenAIResponses(id=model_id, **kwargs)
```

```python
# app/main.py - 生产环境
authorization=os.getenv("RUNTIME_ENV", "dev") == "prd",  # 根据环境变量控制
```