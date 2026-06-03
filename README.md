<div align="center">

<img src="assets/logo-ver2.png" alt="TutorFlow" width="120">

# TutorFlow

一个基于 DeepTutor 开源框架二次开发的 Multi-Agent Workflow Runtime。

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-16-000000?style=flat-square&logo=next.js&logoColor=white)](https://nextjs.org/)
[![React](https://img.shields.io/badge/React-19-61DAFB?style=flat-square&logo=react&logoColor=111)](https://react.dev/)
[![License](https://img.shields.io/badge/License-Apache--2.0-blue?style=flat-square)](LICENSE)

</div>

## 项目定位

TutorFlow 是一个面向复杂任务的多智能体工作流编排与可观测平台。它基于 [HKUDS/DeepTutor](https://github.com/HKUDS/DeepTutor) 的 agent-native 框架进行二次开发，保留了原项目成熟的 Tool / Capability 双层插件模型、统一上下文、CLI / WebSocket / Python SDK 多入口和流式事件协议，并在此基础上加入通用 `agent_workflow` 能力。

项目主线是把 DeepTutor 原有的 agent runtime 抽象成一个更通用的任务编排系统：用户输入一个复杂任务，系统将任务拆分为多个阶段，由不同角色 agent 协作执行，并通过统一事件流实时输出 planning、tool call、tool result、agent handoff、synthesis 和 final result。

> Attribution: TutorFlow is derived from the upstream DeepTutor framework. The internal Python package and CLI command still use the `deeptutor` name to preserve compatibility with the original codebase.

## 核心能力

| 能力 | 说明 |
| --- | --- |
| Multi-Agent Workflow | 新增 `agent_workflow` capability，把复杂任务拆成多阶段、多角色 agent 协作流程。 |
| Streaming Observability | 通过 `StreamBus` 输出 stage、progress、thinking、observation、tool_call、tool_result、sources、result 等结构化事件。 |
| Role-Based Agents | 根据任务类型选择 planner、operator、critic、writer、researcher、analyst、risk、PM 等角色。 |
| Tool-Assisted Execution | 工作流可接入 RAG、Web Search、Code Execution、Reason、Paper Search 等工具。 |
| Capability Registry | 不同任务能力以 manifest 注册，可被 CLI、WebSocket 和 SDK 统一调用。 |
| Runtime Reuse | CLI、Web API、Python SDK 共用同一个 `ChatOrchestrator` 和 session runtime。 |
| Web Trace UI | 前端已有 TracePanels 和统一 WebSocket 消费逻辑，可展示 agent 执行过程。 |

## `agent_workflow` 流程

`agent_workflow` 是这个仓库相对上游框架最重要的通用化改造。它刻意不绑定教育场景，而是面向通用任务编排。

```text
intake -> planning -> execution -> synthesis -> handoff
```

每个阶段的职责：

| Stage | 作用 |
| --- | --- |
| `intake` | 接收任务，归一化 workflow 配置，输出任务摘要。 |
| `planning` | 根据任务类型生成 role-owned workflow steps。 |
| `execution` | 执行每个 agent step，并按策略调用工具。 |
| `synthesis` | 汇总 agent 输出、工具观察和风险点。 |
| `handoff` | 生成最终结构化交付结果。 |

支持的 workflow 类型：

| workflow_type | 角色链路 |
| --- | --- |
| `general` | `planner_agent -> operator_agent -> critic_agent -> writer_agent` |
| `research` | `planner_agent -> researcher_agent -> analyst_agent -> writer_agent` |
| `code_review` | `triage_agent -> inspector_agent -> critic_agent -> writer_agent` |
| `data_analysis` | `planner_agent -> executor_agent -> analyst_agent -> writer_agent` |
| `project_planning` | `requirements_agent -> architect_agent -> risk_agent -> pm_agent` |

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
      +-------+----------------+
      |                        |
      v                        v
ToolRegistry           CapabilityRegistry
      |                        |
      |                        +--> agent_workflow
      |                        +--> chat / deep_research / deep_solve / ...
      v
rag / web_search / code_execution / reason / paper_search
              |
              v
StreamBus -> StreamEvent -> CLI Renderer / WebSocket / Trace UI
```

关键设计点：

- `UnifiedContext` 统一承载用户输入、session、启用工具、知识库、附件、历史引用和 capability config。
- `CapabilityManifest` 描述每个 capability 的名称、阶段、工具依赖、CLI alias 和请求 schema。
- `StreamBus` 是可观测性的核心，负责将 agent 运行过程扇出为可消费的事件流。
- `ToolRegistry` 负责工具发现、别名解析、OpenAI schema 构建和运行期调用。
- `CapabilityRegistry` 负责加载内置能力和插件能力。

## 技术栈

| 层 | 技术 |
| --- | --- |
| Backend | Python 3.11+, FastAPI, Pydantic, Typer, Rich |
| Runtime | ChatOrchestrator, StreamBus, ToolRegistry, CapabilityRegistry |
| Agent Capabilities | `agent_workflow`, `chat`, `deep_research`, `deep_solve`, `deep_question`, `visualize` |
| Tools | RAG, Web Search, Code Execution, Reason, Paper Search |
| Frontend | Next.js 16, React 19, TypeScript, Tailwind CSS |
| Storage | SQLite / JSON local storage, PocketBase optional |
| Dev | Ruff, Black, pytest, Playwright, Docker |

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/henrywu829/TutorFlow.git
cd TutorFlow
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

如果要使用 RAG，再配置 embedding：

```env
EMBEDDING_BINDING=openai
EMBEDDING_MODEL=text-embedding-3-large
EMBEDDING_API_KEY=sk-xxx
EMBEDDING_HOST=https://api.openai.com/v1/embeddings
```

### 4. 安装依赖

CLI / 本地运行：

```bash
python -m pip install -e ".[cli]"
```

Web API / 前端：

```bash
python -m pip install -e ".[server]"
```

开发和测试：

```bash
python -m pip install -e ".[dev]"
```

### 5. 启动

启动后端和前端：

```bash
python scripts/start_web.py
```

或只启动 API：

```bash
deeptutor serve --port 8001
```

默认端口：

| 服务 | 地址 |
| --- | --- |
| Frontend | `http://localhost:3782` |
| Backend API | `http://localhost:8001` |
| Unified WebSocket | `ws://localhost:8001/api/v1/ws` |

## CLI 示例

运行通用多智能体工作流：

```bash
deeptutor run workflow "Plan a backend migration from SQLite to Postgres"
```

指定 workflow 类型：

```bash
deeptutor run agent_workflow "Review this API design for regressions" \
  --config workflow_type=code_review \
  --config max_steps=4 \
  --config output_format=detailed
```

打开工具辅助：

```bash
deeptutor run workflow "Research vector database tradeoffs for a RAG product" \
  -t web_search \
  -t paper_search \
  --config workflow_type=research
```

数据分析类任务：

```bash
deeptutor run agentops "Analyze these product metrics and propose next actions" \
  -t code_execution \
  --config workflow_type=data_analysis
```

查看可用能力：

```bash
deeptutor plugin list
```

启动交互式 REPL：

```bash
deeptutor chat --capability workflow
```

## Python SDK 示例

```python
import asyncio

from deeptutor.app import DeepTutorApp, TurnRequest


async def main() -> None:
    app = DeepTutorApp()
    session, turn = await app.start_turn(
        TurnRequest(
            content="Create a project plan for adding audit logs to a SaaS backend.",
            capability="agent_workflow",
            tools=["web_search"],
            config={
                "workflow_type": "project_planning",
                "max_steps": 4,
                "output_format": "detailed",
            },
        )
    )

    async for event in app.stream_turn(turn["id"]):
        print(event["type"], event.get("stage"), event.get("content"))


asyncio.run(main())
```

## API 入口

| Endpoint | 说明 |
| --- | --- |
| `GET /` | API 健康检查。 |
| `WS /api/v1/ws` | 统一 WebSocket 流式入口，推荐用于消费 workflow trace。 |
| `/api/v1/plugins/*` | 工具和 capability 执行入口。 |
| `/api/v1/sessions/*` | 会话和 turn runtime 管理。 |
| `/api/v1/system/runtime-topology` | Runtime topology 信息。 |
| `/api/v1/knowledge/*` | RAG 知识库管理。 |
| `/api/v1/settings/*` | Provider、模型和 UI 配置。 |

具体路由可从 `deeptutor/api/main.py` 和 `deeptutor/api/routers/` 查看。

## 目录结构

```text
.
├── deeptutor/
│   ├── app/                   # DeepTutorApp facade，供 CLI / Web / SDK 共用
│   ├── api/                   # FastAPI 路由和 WebSocket 入口
│   ├── capabilities/          # Capability 实现，包含 agent_workflow
│   ├── core/                  # StreamEvent、StreamBus、Tool / Capability 协议
│   ├── runtime/               # ChatOrchestrator 和 registry
│   ├── services/              # Session、RAG、LLM、memory、settings 等服务
│   └── tools/                 # 内置工具实现
├── deeptutor_cli/             # Typer CLI
├── web/                       # Next.js 前端与 trace UI
├── tests/                     # Runtime、capability、API 和前端测试
├── scripts/                   # 启动、迁移、测试辅助脚本
├── requirements/              # 分层依赖清单
└── pyproject.toml
```

## 与 DeepTutor 的关系

TutorFlow 不是从零开始重写的项目，而是站在 DeepTutor 的开源 agent-native 架构上做通用化改造：

- 保留 DeepTutor 的 Tool / Capability 双层插件模型。
- 保留 CLI、WebSocket API、Python SDK 三种入口。
- 保留 RAG、Web Search、Code Execution、Reason、Paper Search 等工具能力。
- 保留上游教育场景能力作为可复用 capability，例如 `chat`、`deep_solve`、`deep_question`、`deep_research`。
- 新增并突出 `agent_workflow`，把项目定位从学习平台扩展为通用多智能体任务编排运行时。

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

## Roadmap

- 将 workflow trace 在前端抽象为更明确的 AgentOps 时间线。
- 支持 workflow DAG、条件分支、重试策略和人工确认节点。
- 增加持久化 trace run，支持回放、筛选和对比。
- 提供更多通用 workflow 模板，例如 PR review、incident review、research brief、migration plan。
- 将 `agent_workflow` 的角色 agent 从模板化逻辑逐步替换为更真实的可配置 agent executor。

## 许可与致谢

TutorFlow 基于 DeepTutor 的开源架构和代码进行整理与二次开发。公开发布时请保留原始许可证和必要的 attribution。

- License: [Apache-2.0](LICENSE)
- Upstream framework: [HKUDS/DeepTutor](https://github.com/HKUDS/DeepTutor)
