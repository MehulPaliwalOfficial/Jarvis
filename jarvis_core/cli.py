"""Conversational launcher with explicit per-action approval prompts."""
from __future__ import annotations

from dataclasses import asdict
import uuid

from .planning import PlanValidationError
from .providers import create_provider
from .providers.base import ProviderError
from .runtime import JarvisRuntime


def _show_plan(plan) -> None:
    print(f"\nPlan: {plan.title}")
    print(plan.summary)
    if plan.needs_clarification:
        print(f"JARVIS needs clarification: {plan.clarification_question}")
        return
    if not plan.steps:
        print("No registered capability can perform this request yet. No actions were taken.")
        return
    for index, step in enumerate(plan.steps, 1):
        print(f"{index}. {step.purpose}")
        print(f"   Tool: {step.tool} | Permission: {step.permission}")
        print(f"   Arguments: {step.arguments}")
    print("\nThis is a proposal only. Nothing has been executed.")


def _run_plan(runtime: JarvisRuntime, request: str) -> None:
    plan = runtime.planner.propose(request)
    _show_plan(plan)
    if plan.needs_clarification or not plan.steps:
        return
    for index, step in enumerate(plan.steps, 1):
        print(f"\nStep {index}/{len(plan.steps)}: {step.tool}")
        if step.permission == "read":
            result = runtime.execution.execute(step.tool, step.arguments)
        else:
            # Show the exact action and content before issuing an approval token.
            print("This step changes local data. Review the exact arguments above.")
            confirmation = input("Type YES to approve this one action (anything else cancels): ").strip()
            if confirmation != "YES":
                print("Cancelled. No further steps will run.")
                return
            token = runtime.approvals.approve(step.tool, step.arguments)
            result = runtime.execution.execute(step.tool, step.arguments, approval_token=token)
        if not result.ok:
            print(f"Step was not completed: {result.error}")
            return
        print(f"Result: {result.value}")
    print("\nPlan steps completed.")


def main() -> int:
    runtime = JarvisRuntime()
    if runtime.provider is None:
        try:
            runtime.connect_provider(create_provider(runtime.config.provider, runtime.config.model))
        except ProviderError as exc:
            print(f"\nJARVIS: {exc}")
            print("Set JARVIS_PROVIDER and the matching API key, then launch again.")
            return 2

    session_id = uuid.uuid4().hex
    status = runtime.status()
    print(f"\n{status.name} v{status.version} | provider: {runtime.provider.name} | model: {runtime.provider.model}")
    print("Conversation is stored locally. Memory recall is opt-in.")
    print(f"Workspace: {runtime.config.workspace_dir}")
    print("Commands: /help, /status, /new, /plan <request>, /run <request>, /quit")

    while True:
        try:
            user_text = input("\nYou > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nJARVIS session ended.")
            return 0
        if not user_text:
            continue
        command = user_text.lower()
        if command in {"/quit", "/exit"}:
            print("JARVIS session ended.")
            return 0
        if command == "/help":
            print("Chat normally. /plan proposes actions only. /run proposes, previews, and asks approval before each write. /status shows runtime details; /new starts a fresh session.")
            continue
        if command == "/status":
            for key, value in asdict(runtime.status()).items():
                print(f"{key}: {value}")
            continue
        if command == "/new":
            session_id = uuid.uuid4().hex
            print("Started a new conversation session.")
            continue
        if user_text.startswith("/plan") or user_text.startswith("/run"):
            execute = user_text.startswith("/run")
            prefix = "/run" if execute else "/plan"
            request = user_text[len(prefix):].strip()
            if not request:
                print(f"Usage: {prefix} <describe what you want JARVIS to do>")
                continue
            try:
                if execute:
                    _run_plan(runtime, request)
                else:
                    _show_plan(runtime.planner.propose(request))
            except (PlanValidationError, ProviderError, ValueError) as exc:
                print(f"JARVIS could not create a safe plan: {exc}")
            except Exception:
                runtime.logger.exception("Planning request failed")
                print("JARVIS could not complete the request. No further actions were taken.")
            continue
        try:
            answer = runtime.chat.respond(session_id, user_text)
            print(f"\nJARVIS > {answer}")
        except Exception:
            runtime.logger.exception("Chat request failed")
            print("\nJARVIS > I couldn't complete that request. Check the local log for details.")
