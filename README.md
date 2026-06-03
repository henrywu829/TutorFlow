<div align="center">

<img src="assets/logo-ver2.png" alt="TutorFlow" width="120">

# TutorFlow

一个基于 DeepTutor 开源框架二次开发的 Agent-Native AI 学习助手。

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-16-000000?style=flat-square&logo=next.js&logoColor=white)](https://nextjs.org/)
[![React](https://img.shields.io/badge/React-19-61DAFB?style=flat-square&logo=react&logoColor=111)](https://react.dev/)
[![License](https://img.shields.io/badge/License-Apache--2.0-blue?style=flat-square)](LICENSE)

</div>

## 项目简介

TutorFlow 是我基于 [HKUDS/DeepTutor](https://github.com/HKUDS/DeepTutor) 开源框架整理和二次开发的个人 AI 学习项目。核心运行时、工具/能力分层架构、CLI/API/SDK 入口都继承自 DeepTutor；这个仓库主要用于做个人化改造、学习场景验证和工程能力展示。

它不是一个只会聊天的 AI 页面，而是把普通对话、RAG 知识库、深度解题、题目生成、研究报告、可视化和长期记忆放进同一个 Agent 运行时里。

这个项目的核心目标是探索一个问题：如果 AI Tutor 不只是「回答问题」，而是能围绕学习任务主动调用工具、拆分步骤、记录上下文、沉淀资料，它应该长什么样？

当前项目提供三种入口：

- CLI：适合终端使用、脚本化调用和本地调试。
- Web API / WebSocket：适合接入前端界面和实时流式输出。
- Python SDK facade：适合把 TutorFlow 当成一个可编排的学习 Agent 运行时。

> Attribution: TutorFlow is a personal project built on top of the upstream DeepTutor framework. The internal Python package and CLI command still use the `deeptutor` name to preserve compatibility with the original codebase.

## 我在这个项目里关注的重点

- Agent-Native 架构：用 `ChatOrchestrator` 统一调度不同能力，而不是把所有逻辑堆在一个聊天接口里。
- 两层插件模型：轻量工具负责单点能力，Capability 负责多步骤学习流程。
- 流式事件协议：通过 `StreamBus` 输出阶段、进度、内容、结果和错误，方便 CLI、WebSocket、前端共享同一套运行过程。
- 本地知识库：支持文档索引、RAG 检索、上下文注入，让学习材料真正参与回答。
- 多入口一致性：CLI、Web API、Python 调用都走同一个运行时，减少重复逻辑。
- 个人学习工作台：把会话、笔记、问题本、记忆、可视化、写作辅助等能力收敛到一个项目里。

## 功能概览

| 模块 | 说明 |
| --- | --- |
| Agentic Chat | 默认聊天能力，可以按需调用已启用工具。 |
| Deep Solve | 面向复杂题目的多阶段解题流程：规划、推理、写作。 |
| Deep Question | 根据主题或资料生成练习题，支持难度、题型和数量配置。 |
| Deep Research | 面向开放主题的资料检索、分解研究和报告生成流程。 |
| Knowledge / RAG | 上传学习材料，构建可检索知识库。 |
| Visualize | 生成 SVG、Chart.js、Mermaid 或交互式 HTML 可视化。 |
| Math Animator | 基于 Manim 生成数学动画或分镜图，需要可选依赖。 |
| Co-Writer | Markdown 写作辅助，可结合知识库和会话上下文。 |
| Book Engine | 将学习资料组织成结构化、可交互的内容页面。 |
| TutorBot | 可持久运行的个人 TutorBot 管理能力。 |
| Multi-User / Auth | 可选认证和多用户隔离，默认适合本地单用户使用。 |

## 架构

```text
CLI / WebSocket API / Python SDK
              |
              v
        DeepTutorApp facade
              |
              v
       ChatOrchestrator
              |
      +-------+--------+
      |                |
      v                v
ToolRegistry     CapabilityRegistry
      |                |
      v                v
rag, web_search,  chat, deep_solve,
code_execution,   deep_question,
reason, ...       deep_research, ...
              |
              v
LLM / RAG / Session / Memory / Notebook / Storage services
```

几个关键文件：

| 路径 | 作用 |
| --- | --- |
| `deeptutor/runtime/orchestrator.py` | 统一调度入口，负责把一次用户请求路由到对应 Capability。 |
| `deeptutor/core/stream.py` | 流式事件协议定义。 |
| `deeptutor/core/stream_bus.py` | 异步事件分发。 |
| `deeptutor/core/tool_protocol.py` | Tool 抽象协议。 |
| `deeptutor/core/capability_protocol.py` | Capability 抽象协议。 |
| `deeptutor/runtime/registry/tool_registry.py` | 内置工具发现、注册和执行。 |
| `deeptutor/runtime/registry/capability_registry.py` | 内置能力发现、注册和 manifest 输出。 |
| `deeptutor/app/facade.py` | 提供给 CLI、Web 和 SDK 的稳定应用层 facade。 |
| `deeptutor_cli/main.py` | Typer CLI 入口。 |
| `deeptutor/api/main.py` | FastAPI 应用入口。 |
| `deeptutor/api/routers/unified_ws.py` | 统一 WebSocket 接口。 |
| `web/` | Next.js 前端工作台。 |

## 技术栈

| 层 | 技术 |
| --- | --- |
| Backend | Python 3.11+, FastAPI, Pydantic, Typer, Rich |
| Agent Runtime | ToolRegistry, CapabilityRegistry, ChatOrchestrator, StreamBus |
| LLM / Provider | OpenAI-compatible providers, Anthropic, DeepSeek, Gemini, Ollama, LM Studio 等 |
| RAG | LlamaIndex, embedding adapters, local knowledge base storage |
| Frontend | Next.js 16, React 19, TypeScript, Tailwind CSS |
| Storage | 本地 SQLite / JSON，PocketBase 可选 |
| Dev Tools | Ruff, Black, pytest, Playwright, Docker |

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/<your-name>/TutorFlow.git
cd TutorFlow
```

如果你还没有上传到 GitHub，可以先在本地初始化：

```bash
git init
git add .
git commit -m "Initial TutorFlow personal project"
git branch -M main
git remote add origin git@github.com:<your-name>/TutorFlow.git
git push -u origin main
```

### 2. 创建 Python 环境

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

### 3. 配置环境变量

```bash
cp .env.example .env
```

至少需要配置一个 LLM Provider：

```env
LLM_BINDING=openai
LLM_MODEL=gpt-4o-mini
LLM_API_KEY=sk-xxx
LLM_HOST=https://api.openai.com/v1
```

如果要使用知识库和 RAG，再配置 embedding：

```env
EMBEDDING_BINDING=openai
EMBEDDING_MODEL=text-embedding-3-large
EMBEDDING_API_KEY=sk-xxx
EMBEDDING_HOST=https://api.openai.com/v1/embeddings
```

### 4. 安装依赖

只使用 CLI：

```bash
python -m pip install -e ".[cli]"
```

运行 Web/API：

```bash
python -m pip install -e ".[server]"
```

开发和测试：

```bash
python -m pip install -e ".[dev]"
```

可选扩展：

```bash
python -m pip install -e ".[tutorbot]"
python -m pip install -e ".[matrix]"
python -m pip install -e ".[math-animator]"
```

### 5. 启动

启动后端和前端：

```bash
python scripts/start_web.py
```

也可以通过 CLI 命令启动：

```bash
deeptutor start
```

默认端口：

| 服务 | 地址 |
| --- | --- |
| Frontend | `http://localhost:3782` |
| Backend API | `http://localhost:8001` |
| WebSocket | `ws://localhost:8001/api/v1/ws` |

单独启动 API：

```bash
deeptutor serve --port 8001
```

## CLI 示例

运行普通聊天：

```bash
deeptutor run chat "Explain Fourier transform in simple terms"
```

运行深度解题：

```bash
deeptutor run deep_solve "Solve x^2 - 5x + 6 = 0"
```

使用工具和知识库：

```bash
deeptutor run deep_solve "Explain this theorem" -t rag --kb my-kb
```

生成练习题：

```bash
deeptutor run deep_question "Linear algebra" --config num_questions=5
```

进入交互式聊天：

```bash
deeptutor chat
```

管理知识库：

```bash
deeptutor kb list
deeptutor kb create my-kb --doc textbook.pdf
```

查看插件、记忆和配置：

```bash
deeptutor plugin list
deeptutor memory show
deeptutor config show
```

## Python SDK 示例

```python
import asyncio

from deeptutor.app import DeepTutorApp, TurnRequest


async def main() -> None:
    app = DeepTutorApp()
    session, turn = await app.start_turn(
        TurnRequest(
            content="Explain gradient descent with a small example.",
            capability="chat",
            language="en",
        )
    )

    async for event in app.stream_turn(turn["id"]):
        print(event)


asyncio.run(main())
```

## API 入口

常用服务入口：

| Endpoint | 说明 |
| --- | --- |
| `GET /` | API 健康检查和欢迎信息。 |
| `WS /api/v1/ws` | 统一 WebSocket 流式入口。 |
| `WS /api/v1/chat` | Chat WebSocket 入口。 |
| `WS /api/v1/solve` | Deep Solve WebSocket 入口。 |
| `GET /api/v1/chat/sessions` | Chat 会话列表。 |
| `GET /api/v1/solve/sessions` | Solve 会话列表。 |
| `/api/v1/knowledge/*` | 知识库管理。 |
| `/api/v1/sessions/*` | 会话管理。 |
| `/api/v1/memory/*` | 记忆管理。 |
| `/api/v1/tutorbot/*` | TutorBot 管理。 |

具体路由可从 `deeptutor/api/main.py` 和 `deeptutor/api/routers/` 查看。

## 目录结构

```text
.
├── deeptutor/                 # Python 后端与 Agent runtime
│   ├── api/                   # FastAPI 路由和服务入口
│   ├── app/                   # SDK / CLI / Web 共用 facade
│   ├── capabilities/          # 多阶段 Agent 能力
│   ├── core/                  # StreamEvent、Tool、Capability 协议
│   ├── runtime/               # Orchestrator 和 Registry
│   ├── services/              # LLM、RAG、Session、Memory、Notebook 等服务
│   └── tools/                 # 内置工具实现
├── deeptutor_cli/             # Typer CLI
├── web/                       # Next.js 前端
├── scripts/                   # 启动、更新、迁移和测试脚本
├── requirements/              # 分层依赖清单
├── tests/                     # Python 测试
├── pyproject.toml             # Python 包配置和 optional dependencies
└── Dockerfile / docker-compose.yml
```

## 环境变量速查

| 变量 | 必填 | 说明 |
| --- | --- | --- |
| `LLM_BINDING` | 是 | LLM Provider，例如 `openai`、`deepseek`、`ollama`、`lm_studio`。 |
| `LLM_MODEL` | 是 | 使用的聊天模型。 |
| `LLM_API_KEY` | 是 | Provider API key，本地模型可按 provider 配置留空或填占位值。 |
| `LLM_HOST` | 是 | LLM API base URL。 |
| `EMBEDDING_BINDING` | RAG 需要 | Embedding Provider。 |
| `EMBEDDING_MODEL` | RAG 需要 | Embedding 模型。 |
| `EMBEDDING_API_KEY` | RAG 需要 | Embedding API key。 |
| `EMBEDDING_HOST` | RAG 需要 | Embedding endpoint 完整 URL。 |
| `SEARCH_PROVIDER` | 否 | Web search provider，例如 `brave`、`tavily`、`serper`、`duckduckgo`。 |
| `AUTH_ENABLED` | 否 | 是否启用登录认证，默认 `false`。 |
| `BACKEND_PORT` | 否 | 后端端口，默认 `8001`。 |
| `FRONTEND_PORT` | 否 | 前端端口，默认 `3782`。 |

完整配置见 `.env.example`。

## 测试和质量检查

Python 测试：

```bash
pytest
```

Ruff 检查：

```bash
ruff check .
```

前端测试：

```bash
cd web
npm install
npm run test:node
```

前端构建：

```bash
cd web
npm run build
```

## GitHub 上传前检查

这个项目会产生不少本地数据，上传前建议确认：

- 不提交 `.env`、API key、个人学习资料和运行数据。
- 不提交 `.venv/`、`web/node_modules/`、`data/`、`multi-user/`。
- 不提交大体积实验结果，例如 `result.json`。
- 如果是公开仓库，请保留 `LICENSE`，并在 README 中清楚说明项目基于上游 DeepTutor。
- 首次推送前可以运行 `git status --short` 检查暂存内容。

推荐命令：

```bash
git status --short
git add README.md .gitignore pyproject.toml
git commit -m "Prepare personal project README"
git push
```

## Roadmap

- 补充项目运行截图和核心流程 demo。
- 整理个人二次开发记录，说明相比上游版本的改动点。
- 增加 GitHub Actions，自动运行 Python 和前端测试。
- 精简安装文档，提供更轻量的本地 demo profile。
- 完善 Capability / Tool 插件开发模板。
- 补充更多学习场景评测样例，例如数学题、论文阅读、课程笔记问答。

## 致谢与许可

TutorFlow 基于 DeepTutor 的开源架构和代码进行整理、学习与二次开发。公开发布时请保留原始许可证和必要的 attribution。

- License: [Apache-2.0](LICENSE)
- Upstream framework: [HKUDS/DeepTutor](https://github.com/HKUDS/DeepTutor)
