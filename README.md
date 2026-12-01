# JARVIS

A modular, local-first personal assistant project. The codebase is being developed
in small, testable layers; original feature modules are retained while the new
runtime is introduced.

## Current status

The `foundation/runtime-v1` development line contains:
- environment-driven configuration and rotating logs
- typed capability registry, argument validation, and a guarded execution gateway
- default-deny permissions and one-time, action-bound approval tokens
- local SQLite memory, conversation sessions, and tool audit trail
- provider-neutral chat orchestration (OpenAI-compatible and Gemini REST adapters)
- structured action planning with strict validation
- confined workspace list, read, search, and create-new-file capabilities
- allowlisted desktop app discovery and approval-gated launch (fixed app IDs; no shell or custom arguments)
- CLI launcher, automated tests, and CI workflow

The desktop control center is now the default launcher. Chat, local conversation history,
plan previews, approval prompts, workspace access, and allowlisted app launching are
available. Camera vision, browser research, semantic memory, background automation, and legacy
feature adapters are not yet integrated. Optional push-to-talk and local speech output
are available through the voice extra described below.

## Windows quick start

1. Install Python 3.11 or newer and enable the Python launcher (`py`).
2. Double-click `setup_jarvis.bat` once to create the local virtual environment.
3. Double-click `launch_jarvis.bat` to open the desktop control center.
4. Enter a Gemini or OpenAI API key when prompted. The key is kept in the running process and is not saved by JARVIS.

For terminal mode, run `launch_jarvis.bat --cli`.

## Requirements

- Python 3.11 or newer
- Core runtime uses the Python standard library only

## Configure a model

Set one provider key in your environment. Never commit keys to Git.

PowerShell (Gemini; desktop launcher will also prompt for a key if none is configured):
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

Use `JARVIS_HOME` to choose the local data directory,
`JARVIS_WORKSPACE` to choose the dedicated file workspace,
and `JARVIS_LOG_LEVEL` to change logging verbosity. By default the workspace is
`<JARVIS_HOME>/workspace`. `JARVIS_MEMORY_ENABLED=true` opts into supplying
matching saved memories as model context; memory writes remain explicit.

## Web search

Use `/run search the web for ...` to request a read-only search. JARVIS sends the search terms to DuckDuckGo and returns a small set of public titles, links, and snippets. It does not sign in, submit forms, click page controls, or perform transactions.

## Local memory

JARVIS can search explicitly saved memories, save a new memory, and delete a memory by ID.
Saving and deleting require a separate approval prompt. Automatic background collection is not used.
Memory recall in chat remains opt-in with `JARVIS_MEMORY_ENABLED=true`.

## Optional voice

Install `requirements-voice.txt` to enable the push-to-talk button and local speech output.
Voice input starts only when you press the button. Captured audio is sent to Google's
speech-recognition service for transcription; do not use it for private conversations.
Text-to-speech uses the local `pyttsx3` engine. Voice features are optional and disabled
when their dependencies or microphone are unavailable.

## Planning and execution

- `/plan <request>` creates a proposal only.
- `/run <request>` creates a proposal, displays each step, and executes it.
- Read-only workspace and allowlisted app discovery can run without approval.
- Launching a supported desktop app requires a separate explicit approval for that app ID.
- Creating a new workspace file requires typing `YES` after reviewing the exact
  action. Each side-effecting step has its own one-time approval.
- Existing files are never overwritten. Delete and arbitrary code/shell execution
  are not available.

Desktop app capabilities:
- `apps.list`: report availability of a small fixed catalogue of common applications.
- `apps.launch`: launch one catalogue ID after approval; it never accepts executable paths or command-line arguments and never invokes a shell.

Workspace capabilities:
- `workspace.list`: list up to 100 entries in a workspace directory.
- `workspace.read`: read UTF-8 text files up to 256 KiB.
- `workspace.search`: bounded text search across workspace files.
- `workspace.write_new`: create a new UTF-8 text file up to 64 KiB.

Absolute paths, parent-directory traversal, and symbolic links are rejected.

## Run and test

```bash
python run_jarvis.py          # Desktop control center (default)\npython run_jarvis.py --cli   # Terminal interface\npython -m unittest discover -s tests -v
```

## Security model

- Read-only tools may run without confirmation.
- Write, external-service, and device operations require a one-time approval.
- Public registry invocation cannot authorize side effects; the execution gateway
  is the only supported route for approved write capabilities.
- Arbitrary shell/code execution is denied, even with an approval token.
- Tool arguments are validated again at the execution boundary.
- Model output is untrusted input and cannot grant itself permissions.
- Model requests are sent to the configured provider; do not send sensitive content
  unless you are comfortable with that provider's data practices.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the development plan.
