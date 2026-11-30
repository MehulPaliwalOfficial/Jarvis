# JARVIS

A modular, local-first personal assistant project. The codebase is being developed
in small, testable layers; original feature modules are retained while the new
runtime is introduced.

## Current status

The `foundation/runtime-v1` development line contains:
- environment-driven configuration and rotating logs
- typed capability registry with strict argument schemas
- default-deny permissions and one-time, action-bound approval tokens
- local SQLite memory, conversation sessions, and tool audit trail
- provider-neutral chat orchestration (OpenAI-compatible and Gemini REST adapters)
- structured action planning with strict validation (proposal only; no execution)
- a read-only system status capability
- CLI launcher, automated tests, and CI workflow

This is an early development build. Voice, vision, desktop UI, and legacy feature
adapters are not yet connected to the new runtime. Side-effecting capabilities are
not yet exposed through the CLI approval interface.

## Requirements

- Python 3.11 or newer
- Core runtime uses the Python standard library only

## Configure a model

Set one provider key in your environment. Never commit keys to Git.

PowerShell (Gemini):
```powershell
$env:JARVIS_PROVIDER="gemini"
$env:GEMINI_API_KEY="your-key"
$env:JARVIS_MODEL="gemini-2.5-flash"
python run_jarvis.py
```

PowerShell (OpenAI):
```powershell
$env:JARVIS_PROVIDER="openai"
$env:OPENAI_API_KEY="your-key"
$env:JARVIS_MODEL="gpt-4o-mini"
python run_jarvis.py
```

You can use `JARVIS_HOME` to choose the local data directory and
`JARVIS_LOG_LEVEL` to change logging verbosity. `JARVIS_MEMORY_ENABLED=true`
opts into supplying matching saved memories as model context; memory writes remain
explicit and no automatic memory capture occurs.

## Planning and safe capabilities

Use `/plan <request>` in the CLI to request a structured action proposal. The
read-only `system.status` capability is registered by default. The planner may
propose only registered tools, and its output is validated against each tool's
argument schema. A proposal is not execution.

The execution gateway requires one-time approvals bound to the exact tool and
arguments for every write, external-service, or device operation. Approval tokens
expire and cannot be reused. The current CLI does not yet expose an approval prompt;
side-effecting capabilities are therefore not enabled by default.

## Run and test

```bash
python run_jarvis.py
python -m unittest discover -s tests -v
```

## Security model

- Read-only tools may run without confirmation.
- Write, external-service, and device operations require a one-time explicit approval.
- Arbitrary shell/code execution is denied, even with an approval token.
- Tool arguments are validated against registered schemas.
- Model output is untrusted input and cannot grant itself permissions.
- Model requests are sent to the configured provider; do not send sensitive content
  unless you are comfortable with that provider's data practices.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the development plan.
