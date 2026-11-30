# JARVIS

A modular, local-first personal assistant project. The repository is being developed
in small, testable layers; existing feature modules are retained while the runtime
foundation is introduced.

## Current status

The `foundation/runtime-v1` branch introduces the first safe runtime foundation:

- centralized environment-based configuration
- rotating application logs
- a typed capability registry
- a default-deny permission policy
- an explicit local SQLite memory store
- a minimal CLI launcher and automated tests

This is **not yet a fully functioning conversational assistant**. A model provider,
voice loop, desktop UI, and integrations will be added behind stable interfaces.

## Requirements

- Python 3.11 or newer
- No third-party packages required for the core foundation

## Run

```bash
python run_jarvis.py
```

## Test

```bash
python -m unittest discover -s tests -v
```

## Configuration

Configuration is read from environment variables:

| Variable | Purpose | Default |
|---|---|---|
| `JARVIS_HOME` | Local data directory | `~/.jarvis` |
| `JARVIS_LOG_LEVEL` | Logging verbosity | `INFO` |
| `JARVIS_PROVIDER` | Future model provider identifier | unset |
| `JARVIS_MODEL` | Future model name | unset |
| `JARVIS_MEMORY_ENABLED` | Enable memory feature in future runtime integrations | `false` |

Do not commit API keys, tokens, personal memory, or local configuration.

## Security model

- Read-only tools may run without confirmation.
- Write, external-service, and device operations require explicit confirmation.
- Arbitrary shell/code execution is denied by the core policy until an isolated
  execution environment and a separate approval design are implemented.
- The model is never the authority that grants tool permissions.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the development plan.
