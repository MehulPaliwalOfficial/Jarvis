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
Permission policy and one-time approval service
        |
Typed capability registry + argument validation + audit log
        |
Feature adapters (files, browser, apps, automation, communication)
```

## Implemented foundation

- `jarvis_core/config.py`: environment-driven configuration.
- `jarvis_core/logging_config.py`: centralized rotating logs.
- `jarvis_core/security.py`: permission decisions; arbitrary execution is denied.
- `jarvis_core/tools.py`: typed capability registry and strict argument validation.
- `jarvis_core/approval.py`: expiring, one-use approvals bound to exact arguments and SQLite audit events.
- `jarvis_core/capabilities.py`: basic read-only OS/Python status capability.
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

## Planning and execution boundary

The planner returns a bounded JSON plan. Each step must name a registered tool,
have a short purpose, and use JSON-compatible arguments. Unknown tools, malformed
plans, excessive nesting, and plans that mix clarification with actions are rejected.

The execution gateway validates arguments again at the boundary. Read-only tools
can run directly. Side-effecting tools require an expiring, one-use approval token
bound to the exact tool name and canonical arguments. Approval tokens are hashed in
the local database, and tool attempts are recorded in an audit table. Arbitrary
execution remains denied. The approval issuer must only be called by a trusted UI
after the user explicitly approves a clearly displayed action. The present CLI does
not yet provide that approval UI, so side-effecting capabilities are not exposed.

## Next milestones

1. Add a safe workspace file adapter with path containment and read-size limits.
2. Add a CLI/desktop confirmation interface that previews exact effects before issuing approvals.
3. Migrate safe read-only adapters (weather/search) with tests.
4. Add voice input/output as interruptible asynchronous services.
5. Add semantic memory and document indexing behind a replaceable backend.
6. Add desktop UI and MCP connectors with per-tool access scopes.
7. Consider multi-agent planning only after one-agent task execution is reliable.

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
