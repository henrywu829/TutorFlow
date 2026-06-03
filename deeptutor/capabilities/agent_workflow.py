"""
Agent Workflow Capability
=========================

General-purpose multi-agent workflow orchestration.

This capability deliberately keeps the domain generic: it demonstrates how a
long-running AI task can be decomposed into role-based agents, optional tool
passes, streaming trace events, and a final structured handoff.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any

from deeptutor.capabilities.request_contracts import get_capability_request_schema
from deeptutor.core.capability_protocol import BaseCapability, CapabilityManifest
from deeptutor.core.context import UnifiedContext
from deeptutor.core.stream_bus import StreamBus
from deeptutor.runtime.registry.tool_registry import get_tool_registry


@dataclass(slots=True)
class WorkflowStep:
    """A single role-owned step in the generic workflow."""

    agent: str
    stage: str
    objective: str
    handoff: str


class AgentWorkflowCapability(BaseCapability):
    manifest = CapabilityManifest(
        name="agent_workflow",
        description=(
            "General-purpose multi-agent workflow orchestration with "
            "planning, tool-assisted execution, synthesis, and trace output."
        ),
        stages=["intake", "planning", "execution", "synthesis", "handoff"],
        tools_used=["rag", "web_search", "code_execution", "reason", "paper_search"],
        cli_aliases=["workflow", "agentops"],
        request_schema=get_capability_request_schema("agent_workflow"),
        config_defaults={
            "workflow_type": "general",
            "max_steps": 4,
            "tool_strategy": "auto",
            "output_format": "brief",
        },
    )

    async def run(self, context: UnifiedContext, stream: StreamBus) -> None:
        config = self._normalize_config(context.config_overrides)
        task = context.user_message.strip() or "Run a generic multi-agent workflow."

        async with stream.stage("intake", source=self.name):
            await stream.progress(
                message="Received task and normalized workflow settings.",
                source=self.name,
                stage="intake",
                metadata={
                    "trace_kind": "workflow_intake",
                    "workflow_type": config["workflow_type"],
                    "tool_strategy": config["tool_strategy"],
                    "output_format": config["output_format"],
                },
            )
            await stream.observation(
                self._summarize_task(task),
                source=self.name,
                stage="intake",
                metadata={
                    "agent": "intake_agent",
                    "trace_kind": "agent_observation",
                },
            )

        steps = self._build_steps(task, config["workflow_type"], config["max_steps"])
        async with stream.stage("planning", source=self.name):
            for index, step in enumerate(steps, start=1):
                await stream.progress(
                    message=f"{step.agent}: {step.objective}",
                    source=self.name,
                    stage="planning",
                    metadata={
                        "agent": step.agent,
                        "step_index": index,
                        "total_steps": len(steps),
                        "handoff": step.handoff,
                        "trace_kind": "workflow_plan_step",
                    },
                )

        tool_notes = await self._run_tool_pass(context, stream, task, config["tool_strategy"])
        execution_notes: list[str] = []
        async with stream.stage("execution", source=self.name):
            for index, step in enumerate(steps, start=1):
                note = self._execute_step(step, task, tool_notes)
                execution_notes.append(note)
                await stream.thinking(
                    note,
                    source=self.name,
                    stage="execution",
                    metadata={
                        "agent": step.agent,
                        "step_index": index,
                        "trace_kind": "agent_step_output",
                    },
                )

        synthesis = self._synthesize(task, steps, execution_notes, tool_notes)
        async with stream.stage("synthesis", source=self.name):
            await stream.observation(
                synthesis,
                source=self.name,
                stage="synthesis",
                metadata={
                    "agent": "synthesizer_agent",
                    "trace_kind": "agent_synthesis",
                },
            )

        final = self._format_final(task, steps, synthesis, tool_notes, config["output_format"])
        async with stream.stage("handoff", source=self.name):
            await stream.content(final, source=self.name, stage="handoff")
            await stream.result(
                {
                    "response": final,
                    "workflow_type": config["workflow_type"],
                    "agents": [step.agent for step in steps],
                    "tool_notes": tool_notes,
                    "trace_summary": {
                        "stage_count": len(self.manifest.stages),
                        "step_count": len(steps),
                        "tool_pass_count": len(tool_notes),
                    },
                },
                source=self.name,
            )

    def _normalize_config(self, raw: dict[str, Any] | None) -> dict[str, Any]:
        raw = dict(raw or {})
        workflow_type = str(raw.get("workflow_type") or "general").strip() or "general"
        tool_strategy = str(raw.get("tool_strategy") or "auto").strip() or "auto"
        output_format = str(raw.get("output_format") or "brief").strip() or "brief"
        try:
            max_steps = int(raw.get("max_steps", 4))
        except (TypeError, ValueError):
            max_steps = 4
        return {
            "workflow_type": workflow_type,
            "tool_strategy": tool_strategy,
            "output_format": output_format,
            "max_steps": min(max(max_steps, 2), 8),
        }

    def _summarize_task(self, task: str) -> str:
        compact = " ".join(task.split())
        if len(compact) <= 180:
            return f"Task: {compact}"
        return f"Task: {compact[:177]}..."

    def _build_steps(self, task: str, workflow_type: str, max_steps: int) -> list[WorkflowStep]:
        templates: dict[str, list[WorkflowStep]] = {
            "research": [
                WorkflowStep("planner_agent", "planning", "Decompose the topic into evidence needs.", "researcher_agent"),
                WorkflowStep("researcher_agent", "execution", "Collect external or knowledge-base evidence.", "analyst_agent"),
                WorkflowStep("analyst_agent", "execution", "Compare findings and identify risks or gaps.", "writer_agent"),
                WorkflowStep("writer_agent", "synthesis", "Produce a concise decision-ready summary.", "handoff"),
            ],
            "code_review": [
                WorkflowStep("triage_agent", "planning", "Identify review scope and likely failure modes.", "inspector_agent"),
                WorkflowStep("inspector_agent", "execution", "Inspect behavior, contracts, and edge cases.", "critic_agent"),
                WorkflowStep("critic_agent", "execution", "Prioritize bugs, regressions, and missing tests.", "writer_agent"),
                WorkflowStep("writer_agent", "synthesis", "Return actionable review findings.", "handoff"),
            ],
            "data_analysis": [
                WorkflowStep("planner_agent", "planning", "Translate the analysis question into measurable checks.", "executor_agent"),
                WorkflowStep("executor_agent", "execution", "Run or propose computations and gather outputs.", "analyst_agent"),
                WorkflowStep("analyst_agent", "execution", "Interpret the result and note caveats.", "writer_agent"),
                WorkflowStep("writer_agent", "synthesis", "Summarize conclusions and next steps.", "handoff"),
            ],
            "project_planning": [
                WorkflowStep("requirements_agent", "planning", "Clarify goals, constraints, and stakeholders.", "architect_agent"),
                WorkflowStep("architect_agent", "execution", "Break the goal into system components.", "risk_agent"),
                WorkflowStep("risk_agent", "execution", "Surface risks, dependencies, and validation points.", "pm_agent"),
                WorkflowStep("pm_agent", "synthesis", "Create a prioritized execution plan.", "handoff"),
            ],
        }
        default_steps = [
            WorkflowStep("planner_agent", "planning", "Break the task into concrete work packages.", "operator_agent"),
            WorkflowStep("operator_agent", "execution", "Execute the highest-value work package first.", "critic_agent"),
            WorkflowStep("critic_agent", "execution", "Check assumptions, risks, and quality gaps.", "writer_agent"),
            WorkflowStep("writer_agent", "synthesis", "Prepare the final handoff for the user.", "handoff"),
        ]
        selected = templates.get(workflow_type, default_steps)
        if self._looks_like_code_review(task):
            selected = templates["code_review"]
        elif self._looks_like_data_task(task):
            selected = templates["data_analysis"]
        elif self._looks_like_research(task):
            selected = templates["research"]
        return selected[:max_steps]

    def _looks_like_research(self, task: str) -> bool:
        return bool(re.search(r"\b(research|survey|compare|trend|paper|evidence)\b", task, re.I))

    def _looks_like_code_review(self, task: str) -> bool:
        return bool(re.search(r"\b(code review|bug|regression|test|refactor|diff|pr)\b", task, re.I))

    def _looks_like_data_task(self, task: str) -> bool:
        return bool(re.search(r"\b(data|csv|metric|analy[sz]e|calculate|plot|chart)\b", task, re.I))

    async def _run_tool_pass(
        self,
        context: UnifiedContext,
        stream: StreamBus,
        task: str,
        tool_strategy: str,
    ) -> list[str]:
        enabled = list(context.enabled_tools or [])
        if tool_strategy == "off" or not enabled:
            return []

        registry = get_tool_registry()
        notes: list[str] = []
        candidates: list[tuple[str, dict[str, Any]]] = []

        if "rag" in enabled and context.knowledge_bases:
            candidates.append(("rag", {"query": task, "kb_name": context.knowledge_bases[0]}))
        if "web_search" in enabled and self._looks_like_research(task):
            candidates.append(("web_search", {"query": task}))
        if "paper_search" in enabled and re.search(r"\b(paper|arxiv|research)\b", task, re.I):
            candidates.append(("paper_search", {"query": task}))
        if "code_execution" in enabled and self._looks_like_data_task(task):
            candidates.append(
                (
                    "code_execution",
                    {
                        "intent": (
                            "Inspect the task and provide a minimal Python "
                            "calculation or validation plan. Task: "
                            f"{task}"
                        ),
                        "timeout": 20,
                    },
                )
            )

        if not candidates:
            return []

        async with stream.stage("execution", source=self.name, metadata={"phase": "tool_pass"}):
            for tool_name, args in candidates[:3]:
                await stream.tool_call(
                    tool_name=tool_name,
                    args=args,
                    source=self.name,
                    stage="execution",
                    metadata={
                        "agent": "tool_router_agent",
                        "trace_kind": "tool_call",
                    },
                )
                try:
                    result = await registry.execute(
                        tool_name,
                        **args,
                        session_id=context.session_id,
                        turn_id=str(context.metadata.get("turn_id", "")),
                    )
                except Exception as exc:
                    note = f"{tool_name} failed: {exc}"
                    notes.append(note)
                    await stream.tool_result(
                        tool_name=tool_name,
                        result=note,
                        source=self.name,
                        stage="execution",
                        metadata={
                            "agent": "tool_router_agent",
                            "trace_kind": "tool_error",
                        },
                    )
                    continue

                content = str(result.content or "").strip()
                note = f"{tool_name}: {content[:500]}"
                notes.append(note)
                await stream.tool_result(
                    tool_name=tool_name,
                    result=content or "Tool completed with no text output.",
                    source=self.name,
                    stage="execution",
                    metadata={
                        "agent": "tool_router_agent",
                        "trace_kind": "tool_result",
                        "sources": result.sources,
                        "success": result.success,
                    },
                )
                if result.sources:
                    await stream.sources(result.sources, source=self.name, stage="execution")

        return notes

    def _execute_step(self, step: WorkflowStep, task: str, tool_notes: list[str]) -> str:
        evidence_hint = ""
        if tool_notes:
            evidence_hint = f" Uses {len(tool_notes)} tool observation(s) as supporting context."
        return (
            f"{step.agent} completed: {step.objective} "
            f"For task `{self._short(task, 90)}`, next handoff is `{step.handoff}`."
            f"{evidence_hint}"
        )

    def _synthesize(
        self,
        task: str,
        steps: list[WorkflowStep],
        execution_notes: list[str],
        tool_notes: list[str],
    ) -> str:
        agents = ", ".join(step.agent for step in steps)
        tool_line = (
            f"Tool pass contributed {len(tool_notes)} observation(s)."
            if tool_notes
            else "No external tool pass was required for this run."
        )
        return (
            f"Workflow synthesized by {agents}. {tool_line} "
            f"The task should be handled as staged work: clarify scope, execute "
            f"the main evidence or implementation path, critique risks, then hand "
            f"off a compact result."
        )

    def _format_final(
        self,
        task: str,
        steps: list[WorkflowStep],
        synthesis: str,
        tool_notes: list[str],
        output_format: str,
    ) -> str:
        if output_format == "json":
            agents = ", ".join(f'"{step.agent}"' for step in steps)
            return (
                "{\n"
                f'  "task": "{self._escape_json(self._short(task, 180))}",\n'
                f'  "agents": [{agents}],\n'
                f'  "tool_observations": {len(tool_notes)},\n'
                f'  "summary": "{self._escape_json(synthesis)}"\n'
                "}"
            )

        plan_lines = "\n".join(
            f"- {index}. {step.agent}: {step.objective}"
            for index, step in enumerate(steps, start=1)
        )
        evidence = ""
        if output_format == "detailed" and tool_notes:
            evidence = "\n\nTool observations:\n" + "\n".join(
                f"- {self._short(note, 220)}" for note in tool_notes
            )
        return (
            "## Agent Workflow Handoff\n\n"
            f"Task: {self._short(task, 240)}\n\n"
            "Agents and stages:\n"
            f"{plan_lines}\n\n"
            f"Summary: {synthesis}"
            f"{evidence}"
        )

    def _short(self, value: str, limit: int) -> str:
        compact = " ".join(str(value).split())
        if len(compact) <= limit:
            return compact
        return compact[: limit - 3] + "..."

    def _escape_json(self, value: str) -> str:
        return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
