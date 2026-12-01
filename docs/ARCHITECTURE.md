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
Feature adapters (workspace, browser, apps, automation, communication)
```

## Implemented foundation

- `jarvis_core/config.py`: environment-driven configuration and workspace root.
- `jarvis_core/logging_config.py`: centralized rotating logs.
- `jarvis_core/security.py`: permission decisions; arbitrary execution is denied.
- `jarvis_core/tools.py`: typed registry; public invocation cannot authorize side effects.
- `jarvis_core/approval.py`: expiring, one-use approvals bound to exact arguments and SQLite audit events.
- `jarvis_core/capabilities.py`: system status, workspace, local memory, read-only web search, and allowlisted desktop app capabilities.
- `jarvis_core/app_control.py`: fixed-ID application discovery and launch without shell execution or caller-supplied arguments.
- `jarvis_core/workspace.py`: path-confined local file operations with size and entry limits.
- `jarvis_core/memory.py`: explicit local SQLite memory CRUD; semantic retrieval is not implemented.
- `jarvis_core/conversations.py`: isolated, persistent SQLite sessions.
- `jarvis_core/providers/`: provider-neutral contract plus OpenAI-compatible and Gemini REST adapters.
- `jarvis_core/chat.py`: conversation orchestration; provider output remains plain text.
- `jarvis_core/planning.py`: bounded structured proposals validated against registered tools.
- `jarvis_core/runtime.py`: composition root.
- `jarvis_core/desktop.py`: Tkinter desktop control center with threaded chat/planning, explicit approval dialogs, and optional push-to-talk/local TTS.
- `jarvis_core/voice.py`: optional explicit microphone capture with cloud transcription and local speech output.
- `jarvis_core/web_search.py`: bounded read-only DuckDuckGo search; results are untrusted reference material.
- `run_jarvis.py`: desktop-first launcher; `--cli` selects terminal mode.

## Workspace and approval boundary

The workspace root defaults to `<JARVIS_HOME>/workspace` and can be changed with
`JARVIS_WORKSPACE`. Operations reject absolute paths, parent traversal, symbolic
links, and paths that resolve outside the configured root. Reads are capped at
256 KiB; new files are capped at 64 KiB and existing files are never overwritten.
Search is bounded by file count, total bytes, and result count.

The planner never executes actions. `/run` displays its proposal and asks for an
exact `YES` confirmation before each write. Tokens are short-lived, one-use, and
bound to the exact tool and arguments. Public registry calls cannot authorize
side effects; the execution gateway uses an internal authorization boundary.
Arbitrary execution remains disabled.

## Next milestones

1. Expand web research with source inspection and clear untrusted-content handling; current search is title/snippet only.
2. Expand allowlisted application discovery carefully; current launch support is limited to fixed app IDs and explicit approval.
3. Improve optional voice reliability and add an offline speech-recognition option.
4. Add semantic memory and document indexing behind a replaceable backend; current memory is explicit text matching.
5. Add scoped MCP connectors and a signed Windows installer/package.
6. Consider multi-agent planning only after single-agent task execution is reliable.

## External design references

OpenClaw, AgentScope, OpenJarvis, ZeroClaw, Khoj, LEANN, and DeepChat informed
architectural comparisons. These are design references, not copied source code.
Re-check upstream licenses and versions before adopting implementation code.

## Existing modules

The original `Brain/`, `Body/`, `Core/`, and `Features/` trees remain in place.
They are not imported by the new startup path until each module has been reviewed,
wrapped, and covered by tests.


## Local reminders

The current runtime initializes a SQLite-backed `ReminderStore`. Read-only capabilities list reminders and query overdue items; create and complete operations are routed through the one-time approval gateway. Timestamps are normalized to UTC and require an explicit timezone offset. This is storage and due-state querying only: no background process, OS notification integration, or guarantee of alert delivery is implemented yet.
