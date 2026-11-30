# JARVIS architecture and implementation plan

## Design goals

1. Keep the application modular and replaceable at subsystem boundaries.
2. Keep the model outside the security boundary: model output is untrusted input.
3. Make tool execution typed, observable, testable, and permission checked.
4. Keep personal data local by default and make memory writes explicit.
5. Preserve existing feature modules while migrating them behind stable interfaces.

## Runtime layers

```text
Desktop / CLI / Voice
        |
Conversation and session coordinator
        |
Provider interface ---- Local conversation and opt-in memory
        |
Intent interpretation and structured action proposals
        |
Permission policy and confirmation interface
        |
Typed capability registry
        |
Feature adapters (files, browser, apps, automation, communication)
```

## Implemented foundation

- `jarvis_core/config.py`: environment-driven configuration.
- `jarvis_core/logging_config.py`: centralized rotating logs.
- `jarvis_core/security.py`: permission decisions; arbitrary execution is denied.
- `jarvis_core/tools.py`: typed capability registry and enforcement boundary.
- `jarvis_core/memory.py`: explicit local SQLite memory CRUD; semantic retrieval is not implemented.
- `jarvis_core/conversations.py`: isolated, persistent SQLite sessions.
- `jarvis_core/providers/`: provider-neutral contract plus OpenAI-compatible and Gemini REST adapters.
- `jarvis_core/chat.py`: conversation orchestration; provider output remains plain text.
- `jarvis_core/planning.py`: bounded structured proposals validated against registered tools; no execution path.
- `jarvis_core/runtime.py`: composition root.
- `run_jarvis.py`: CLI launcher.

## Provider configuration

Use `JARVIS_PROVIDER=gemini` with `GEMINI_API_KEY`, or
`JARVIS_PROVIDER=openai` with `OPENAI_API_KEY`. Optional `JARVIS_MODEL`
selects the model. OpenAI-compatible endpoints can use `OPENAI_BASE_URL`.

Conversation history is stored locally in SQLite. Memory context is disabled by
default and can be enabled with `JARVIS_MEMORY_ENABLED=true`. Memory entries are
only added through explicit application calls; the chat loop does not silently
save personal details.

## Planning contract

The planner returns a bounded JSON plan. Each step must name a registered tool,
have a short purpose, and use JSON-compatible arguments. Unknown tools, malformed
plans, excessive nesting, and plans that mix clarification with actions are rejected.
A plan is a proposal only. A separate approval interface and execution service must
be implemented before any action can run.

## Next milestones

1. Add schemas for tool arguments and an auditable approval service.
2. Migrate safe read-only adapters (system status, weather/search) with tests.
3. Add voice input/output as interruptible asynchronous services.
4. Add semantic memory and document indexing behind a replaceable backend.
5. Add desktop UI and MCP connectors with per-tool access scopes.
6. Consider multi-agent planning only after one-agent task execution is reliable.

## External design references

- OpenClaw: runtime boundaries, sessions, and extension design.
- AgentScope: observable agent workflows and explicit orchestration.
- Official MCP Python SDK: protocol-level integration should use the maintained SDK
  when MCP client/server support is introduced, rather than a home-grown protocol.

These are architectural references, not copied source code. Re-check upstream
licenses and versions before adopting implementation code or dependencies.

## Existing modules

The original `Brain/`, `Body/`, `Core/`, and `Features/` trees remain in place.
They are not imported by the new startup path until each module has been reviewed,
wrapped, and covered by tests.
