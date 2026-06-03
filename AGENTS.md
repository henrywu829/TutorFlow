# TutorFlow — Multi-Agent Workflow Runtime

## Overview

TutorFlow is a **multi-agent workflow runtime and observability platform**
built on top of the upstream DeepTutor agent-native framework.

The project keeps DeepTutor's two-layer plugin model (Tools + Capabilities)
and three entry points (CLI, WebSocket API, Python SDK), then adds a generic
`agent_workflow` capability for role-based task orchestration.

## Architecture

```
Entry Points:  CLI (Typer)  |  WebSocket /api/v1/ws  |  Python SDK
                    ↓                   ↓                   ↓
              ┌─────────────────────────────────────────────────┐
              │              ChatOrchestrator                    │
              │   routes to agent_workflow, chat, or any         │
              │   selected Capability                            │
              └──────────┬──────────────┬───────────────────────┘
                         │              │
              ┌──────────▼──┐  ┌────────▼──────────┐
              │ ToolRegistry │  │ CapabilityRegistry │
              │  (Level 1)   │  │   (Level 2)        │
              └──────────────┘  └────────────────────┘
```

### Level 1 — Tools

Lightweight single-function tools the LLM calls on demand:

| Tool                | Description                                    |
| ------------------- | ---------------------------------------------- |
| `rag`               | Knowledge base retrieval (RAG)                 |
| `web_search`        | Web search with citations                      |
| `code_execution`    | Sandboxed Python execution                     |
| `reason`            | Dedicated deep-reasoning LLM call              |
| `brainstorm`        | Breadth-first idea exploration with rationale  |
| `paper_search`      | arXiv academic paper search                    |
| `geogebra_analysis` | Image → GeoGebra commands (4-stage vision pipeline) |

### Level 2 — Capabilities

Multi-step agent pipelines that take over the conversation:

| Capability       | Stages                                         |
| ---------------- | ---------------------------------------------- |
| `agent_workflow` | intake → planning → execution → synthesis → handoff |
| `chat`           | responding (default, tool-augmented)           |
| `deep_solve`     | planning → reasoning → writing                 |
| `deep_question`  | ideation → evaluation → generation → validation |
| `deep_research`  | rephrasing → decomposing → researching → reporting |

### Workflow Types

`agent_workflow` supports generic task orchestration and specialized templates:

| workflow_type      | Role chain                                      |
| ------------------ | ----------------------------------------------- |
| `general`          | planner → operator → critic → writer            |
| `research`         | planner → researcher → analyst → writer         |
| `code_review`      | triage → inspector → critic → writer            |
| `data_analysis`    | planner → executor → analyst → writer           |
| `project_planning` | requirements → architect → risk → PM            |

## CLI Usage

```bash
# Install CLI
pip install -e ".[cli]"

# Run the generic multi-agent workflow runtime
deeptutor run workflow "Plan a backend migration from SQLite to Postgres"
deeptutor run agent_workflow "Review this API design" --config workflow_type=code_review
deeptutor run agentops "Analyze product metrics" -t code_execution --config workflow_type=data_analysis

# Interactive REPL
deeptutor chat --capability workflow
# (inside the REPL: /regenerate or /retry re-runs the last user message)

# Knowledge bases
deeptutor kb list
deeptutor kb create my-kb --doc textbook.pdf

# Plugins & memory
deeptutor plugin list
deeptutor memory show

# API server (requires .[server])
deeptutor serve --port 8001
```

## Key Files

| Path                          | Purpose                              |
| ----------------------------- | ------------------------------------ |
| `deeptutor/runtime/orchestrator.py` | ChatOrchestrator — unified entry     |
| `deeptutor/core/stream.py`          | StreamEvent protocol                 |
| `deeptutor/core/stream_bus.py`      | Async event fan-out                  |
| `deeptutor/core/tool_protocol.py`   | BaseTool abstract class              |
| `deeptutor/core/capability_protocol.py` | BaseCapability abstract class    |
| `deeptutor/core/context.py`         | UnifiedContext dataclass             |
| `deeptutor/capabilities/agent_workflow.py` | Generic workflow orchestration |
| `deeptutor/runtime/registry/tool_registry.py` | Tool discovery & registration |
| `deeptutor/runtime/registry/capability_registry.py` | Capability discovery & registration |
| `deeptutor/runtime/mode.py`         | RunMode (CLI vs SERVER)              |
| `deeptutor/capabilities/`           | Built-in capability wrappers         |
| `deeptutor/tools/builtin/`          | Built-in tool wrappers               |
| `deeptutor_cli/main.py`             | Typer CLI entry point                |
| `deeptutor/api/routers/unified_ws.py` | Unified WebSocket endpoint         |

## Capability Development

Add or modify a capability under `deeptutor/capabilities/`, then register it
from `deeptutor/runtime/bootstrap/builtin_capabilities.py`.

Minimal capability:
```python
from deeptutor.core.capability_protocol import BaseCapability, CapabilityManifest
from deeptutor.core.context import UnifiedContext
from deeptutor.core.stream_bus import StreamBus

class MyCapability(BaseCapability):
    manifest = CapabilityManifest(
        name="my_capability",
        description="My custom workflow capability",
        stages=["step1", "step2"],
    )

    async def run(self, context: UnifiedContext, stream: StreamBus) -> None:
        async with stream.stage("step1", source=self.name):
            await stream.content("Working on step 1...", source=self.name)
        await stream.result({"response": "Done!"}, source=self.name)
```

## Dependency Layers

Defined in `pyproject.toml` `[project.optional-dependencies]`. Mirrored as flat
lists in `requirements/*.txt` for Docker/CI installs without source code.

```
.[cli]            — CLI full (LLM + RAG + providers + document parsing)
.[server]         — .[cli] + FastAPI/uvicorn (for Web/API)
.[tutorbot]       — .[server] + TutorBot agent engine + channel SDKs
.[matrix]         — Matrix channel for TutorBot (matrix-nio[e2e]; needs libolm)
.[math-animator]  — Manim addon (for `deeptutor animate`)
.[dev]            — .[server] + test/lint tools
.[all]            — Everything above
```
