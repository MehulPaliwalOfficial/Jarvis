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
Provider interface ---- Context and memory
        |
Planner and structured action proposals
        |
Permission policy and confirmation UI
        |
Typed capability registry
        |
Feature adapters (files, browser, apps, devices, communication)
```

The permission policy is an independent enforcement point. A model response or
planner decision cannot override it. Read-only operations are permitted by default;
side-effecting operations require confirmation; arbitrary shell/code execution is
denied until a sandbox is implemented.

## Current foundation

- `jarvis_core/config.py`: environment-driven configuration; secrets are not read
  from tracked JSON files.
- `jarvis_core/logging_config.py`: centralized rotating logs.
- `jarvis_core/security.py`: permission decisions.
- `jarvis_core/tools.py`: typed tool registry and enforcement boundary.
- `jarvis_core/memory.py`: explicit local SQLite memory CRUD. This is not vector
  search; semantic retrieval is a later adapter.
- `jarvis_core/runtime.py`: composition root.
- `run_jarvis.py`: safe development launcher.

## Next milestones

1. Add provider protocol and a single OpenAI/Gemini/local-model adapter interface.
2. Add structured conversation/session persistence with opt-in controls.
3. Add confirmation UX and audited tool execution.
4. Migrate existing file, app, browser, and automation features as adapters.
5. Add voice input/output as interruptible asynchronous services.
6. Add semantic memory and document indexing behind a replaceable backend.
7. Add desktop UI and MCP connectors.
8. Consider multi-agent planning only after one-agent task execution is reliable.

## Existing modules

The original `Brain/`, `Body/`, `Core/`, and `Features/` trees remain in place.
They are not imported by the new foundation until each module has been reviewed,
wrapped, and covered by tests. This avoids accidentally activating legacy code with
unreviewed side effects during startup.
