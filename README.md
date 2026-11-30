# JARVIS

A modular, local-first personal assistant project. The codebase is being developed
in small, testable layers; original feature modules are retained while the new
runtime is introduced.

## Current status

The `foundation/runtime-v1` development line contains:
- environment-driven configuration and rotating logs
- a typed capability registry and default-deny permission policy
- local SQLite memory and conversation sessions
- provider-neutral chat orchestration
- OpenAI-compatible and Google Gemini REST adapters
- structured action planning with strict validation (proposal only; no execution)
- CLI launcher, automated tests, and CI workflow

This is an early development build. Voice, vision, desktop UI, and legacy feature
adapters are not yet connected to the new runtime.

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

## Planning

Use `/plan <request>` in the CLI to ask JARVIS for a structured action proposal.
The proposal is checked against registered capabilities and is never executed.
No capabilities are registered by default yet, so the planner will explain that
execution adapters need to be added before it can propose concrete tool calls.

## Run and test

```bash
python run_jarvis.py
python -m unittest discover -s tests -v
```

## Security model

- Read-only tools may run without confirmation.
- Write, external-service, and device operations require explicit confirmation.
- Arbitrary shell/code execution is denied until an isolated execution environment
  and a separate approval design are implemented.
- Model output is treated as untrusted input and cannot grant itself permissions.
- Model requests are sent to the configured provider; do not send sensitive content
  unless you are comfortable with that provider's data practices.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the development plan.
