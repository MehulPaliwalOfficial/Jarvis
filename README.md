# JARVIS

A modular, local-first personal assistant project. The new runtime is developed
in small, testable layers; the original feature modules remain in the repository
but are not loaded into the safe startup path.

## Current status

The `foundation/runtime-v1` development line includes:
- Desktop control center (Tkinter) and terminal interface
- Gemini and OpenAI-compatible conversational model adapters
- Local SQLite conversation history, explicitly managed text memories, and persistent local reminders
- Structured planning, typed capabilities, default-deny permissions, one-time approvals, and an audit trail
- Confined workspace list/read/search/create-new-file operations
- Fixed-ID desktop application discovery and approval-gated launch
- Bounded read-only DuckDuckGo web search (titles, snippets, and links only)
- Optional push-to-talk speech input and local text-to-speech
- Windows setup/launch scripts and automated CI tests

Not yet integrated: camera vision, browser page interaction, semantic memory/document indexing,
reliable background scheduling, scoped MCP integrations, signed installer packaging, and
migration of the original legacy feature modules.

## Windows quick start

1. Install Python 3.11 or newer and enable the Python launcher (`py`).
2. Double-click `setup_jarvis.bat` once to create the local virtual environment.
3. Double-click `launch_jarvis.bat` to open the desktop control center.
4. Enter a Gemini or OpenAI API key when prompted. The key is held in process memory and is not saved by JARVIS.

For terminal mode, run `launch_jarvis.bat --cli`.

## Requirements and model configuration

The core runtime uses Python's standard library. Configure a provider key in your
environment (never commit keys to Git).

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

Use `JARVIS_HOME` to choose the local data directory, `JARVIS_WORKSPACE` to
choose the dedicated workspace, and `JARVIS_LOG_LEVEL` to change logging verbosity.
By default the workspace is `<JARVIS_HOME>/workspace`.
Set `JARVIS_MEMORY_ENABLED=true` to opt in to matching saved memories as model context.

## Local reminders

JARVIS can store reminders in its local SQLite database, list upcoming items, report
which reminders are already due, and mark reminders complete. The desktop app checks
for due reminders at startup and provides Reminders and Due controls plus `/reminders`
and `/due` commands. Creating and completing
a reminder require explicit approval. Due times must be ISO-8601 timestamps with an
explicit timezone offset (for example, `2027-01-01T09:00:00+05:30`). This is persistent
reminder storage, not a background scheduler: JARVIS does not yet wake itself up or
send desktop notifications while closed.

## Web search

Use `/run search the web for ...` to request read-only public search. Search terms
are sent to DuckDuckGo. JARVIS returns up to five public titles, snippets, and links;
it does not click page controls, sign in, submit forms, or perform transactions.
Search results are untrusted reference material.

## Local memory

JARVIS can search explicitly saved memories, save a new memory, and delete a memory
by ID. Saving and deleting require separate approval. Automatic background collection
is not used. Memory recall in chat remains opt-in.

## Optional voice

Install optional dependencies from the repository root:
```powershell
.venv\\Scripts\\python.exe -m pip install -r requirements-voice.txt
```

Push-to-talk records only after the button is pressed. Audio is sent to Google's
speech-recognition service for transcription; do not use this feature for private
conversations. Text-to-speech uses local `pyttsx3`. Voice is optional and may require
separate microphone/PyAudio troubleshooting on Windows.

## Planning and execution

- `/plan <request>` creates a proposal only.
- `/run <request>` creates a proposal, displays each step, and requests separate approval before each side effect.
- Launching a supported desktop app requires approval for that fixed app ID.
- Creating a new workspace file requires reviewing the exact action and typing `YES`.
- Existing files are never overwritten. Delete and arbitrary code/shell execution are unavailable.

Workspace operations are confined to the configured workspace. Absolute paths,
parent traversal, and symbolic links are rejected. Reads are capped at 256 KiB;
new files are capped at 64 KiB.

## Run and test

```powershell
python run_jarvis.py
python run_jarvis.py --cli
python -m unittest discover -s tests -v
```

GitHub Actions tests Python 3.11 and 3.12 on Windows and Ubuntu. CI tests do not
replace a real smoke test on the target Windows machine.

## Security model

- Read-only tools may run without confirmation.
- Write and external-service operations require a one-time approval.
- Public registry invocation cannot authorize side effects; the execution gateway
  is the only supported route for approved write capabilities.
- Arbitrary shell/code execution is denied, even with an approval token.
- Tool arguments are validated at the execution boundary.
- Model output is untrusted and cannot grant itself permissions.
- Model requests are sent to the configured provider; avoid sending sensitive content
  unless you are comfortable with that provider's data practices.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the architecture and migration plan.
