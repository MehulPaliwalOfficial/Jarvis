"""Tkinter desktop interface for JARVIS; no hidden microphone or camera access."""
from __future__ import annotations

import os
import queue
import threading
import uuid
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from .planning import PlanValidationError
from .providers import create_provider
from .providers.base import ProviderError
from .runtime import JarvisRuntime
from .voice import VoiceService, VoiceUnavailable


class JarvisDesktop:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("JARVIS")
        self.root.geometry("980x700")
        self.root.minsize(720, 520)
        self.runtime = JarvisRuntime()
        self.voice = VoiceService()
        self.session_id = uuid.uuid4().hex
        self.events: queue.Queue[tuple[str, object]] = queue.Queue()
        self._configure_theme()
        self._build_ui()
        self._configure_provider()
        self._refresh_status()
        self.root.after(100, self._drain_events)
        self.root.after(800, self.check_due_reminders)
        self.root.protocol("WM_DELETE_WINDOW", self._close)

    def _configure_theme(self) -> None:
        self.root.configure(bg="#10141d")
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background="#10141d")
        style.configure("TLabel", background="#10141d", foreground="#e8edf5")
        style.configure("Muted.TLabel", background="#10141d", foreground="#91a0b5")
        style.configure("TButton", padding=8)

    def _build_ui(self) -> None:
        outer = ttk.Frame(self.root, padding=16)
        outer.pack(fill="both", expand=True)
        header = ttk.Frame(outer)
        header.pack(fill="x")
        ttk.Label(header, text="JARVIS", font=("Segoe UI", 22, "bold")).pack(side="left")
        self.status = ttk.Label(header, text="Starting…", style="Muted.TLabel")
        self.status.pack(side="right")
        ttk.Label(outer, text="Local conversation history • explicit action approvals • no background recording",
                  style="Muted.TLabel").pack(anchor="w", pady=(2, 12))

        self.transcript = tk.Text(
            outer, wrap="word", state="disabled", bg="#171e2a", fg="#e8edf5",
            insertbackground="#ffffff", relief="flat", padx=16, pady=14,
            font=("Segoe UI", 11), spacing1=4, spacing3=8,
        )
        self.transcript.pack(fill="both", expand=True)
        self.transcript.tag_configure("you", foreground="#7dd3fc", font=("Segoe UI", 10, "bold"))
        self.transcript.tag_configure("jarvis", foreground="#a7f3d0", font=("Segoe UI", 10, "bold"))
        self.transcript.tag_configure("system", foreground="#fcd34d", font=("Segoe UI", 9, "italic"))

        controls = ttk.Frame(outer)
        controls.pack(fill="x", pady=(12, 0))
        self.message = tk.StringVar()
        self.entry = ttk.Entry(controls, textvariable=self.message, font=("Segoe UI", 11))
        self.entry.pack(side="left", fill="x", expand=True, ipady=8)
        self.entry.bind("<Return>", lambda _event: self.send())
        self.send_button = ttk.Button(controls, text="Send", command=self.send)
        self.send_button.pack(side="left", padx=(8, 0))
        ttk.Button(controls, text="New chat", command=self.new_chat).pack(side="left", padx=(8, 0))
        ttk.Button(controls, text="Help", command=self.show_help).pack(side="left", padx=(8, 0))
        ttk.Button(controls, text="Reminders", command=self.show_reminders).pack(side="left", padx=(8, 0))
        ttk.Button(controls, text="Due", command=self.check_due_reminders).pack(side="left", padx=(8, 0))
        self.voice_button = ttk.Button(outer, text="Push to talk (audio sent to Google for transcription)", command=self.listen, state="normal" if self.voice.input_available else "disabled")
        self.voice_button.pack(anchor="w", pady=(8, 0))
        self.speak_replies = tk.BooleanVar(value=False)
        self.speak_toggle = ttk.Checkbutton(outer, text="Read JARVIS replies aloud (local speech)", variable=self.speak_replies, state="normal" if self.voice.output_available else "disabled")
        self.speak_toggle.pack(anchor="w", pady=(4, 0))
        self._append("system", "JARVIS desktop is ready. Connect a model provider to begin.")

    def _configure_provider(self) -> None:
        if self.runtime.provider is not None:
            self._append("system", f"Connected to {self.runtime.provider.name} ({self.runtime.provider.model}).")
            return
        provider_name = simpledialog.askstring(
            "Connect a model", "Provider: enter gemini or openai", parent=self.root
        )
        if not provider_name:
            self._append("system", "No model connected. Restart JARVIS after configuring a provider.")
            return
        provider_name = provider_name.strip().lower()
        if provider_name not in {"gemini", "openai"}:
            messagebox.showerror("Unsupported provider", "Choose gemini or openai.", parent=self.root)
            return
        key_name = "GEMINI_API_KEY" if provider_name == "gemini" else "OPENAI_API_KEY"
        api_key = simpledialog.askstring(
            "API key", f"Enter {key_name}. It is kept only in this process and is not saved by JARVIS.",
            show="*", parent=self.root
        )
        if not api_key:
            self._append("system", "No API key supplied; chat is unavailable until restart with a configured key.")
            return
        os.environ[key_name] = api_key.strip()
        model_default = "gemini-2.5-flash" if provider_name == "gemini" else "gpt-4o-mini"
        model = simpledialog.askstring("Model", "Model name:", initialvalue=model_default, parent=self.root)
        os.environ["JARVIS_PROVIDER"] = provider_name
        os.environ["JARVIS_MODEL"] = (model or model_default).strip()
        try:
            self.runtime.connect_provider(create_provider(provider_name, os.environ["JARVIS_MODEL"]))
            self._append("system", f"Connected to {provider_name}. The API key was not written to disk.")
        except ProviderError as exc:
            self._append("system", f"Provider connection failed: {exc}")

    def _append(self, speaker: str, text: str) -> None:
        self.transcript.configure(state="normal")
        label = {"you": "YOU", "jarvis": "JARVIS", "system": "SYSTEM"}.get(speaker, speaker.upper())
        self.transcript.insert("end", f"{label}\n", speaker)
        self.transcript.insert("end", text + "\n\n")
        self.transcript.configure(state="disabled")
        self.transcript.see("end")

    def _refresh_status(self) -> None:
        state = self.runtime.status()
        provider = self.runtime.provider.name if self.runtime.provider else "not connected"
        self.status.configure(text=f"{provider}  •  {state.registered_tools} capabilities  •  safe mode")
        
    def _set_busy(self, busy: bool) -> None:
        self.send_button.configure(state="disabled" if busy else "normal")
        self.entry.configure(state="disabled" if busy else "normal")
        if not busy:
            self.entry.focus_set()

    def send(self) -> None:
        text = self.message.get().strip()
        if not text:
            return
        self.message.set("")
        self._append("you", text)
        if text.lower() in {"/help", "help"}:
            self.show_help()
            return
        if text.lower() == "/new":
            self.new_chat()
            return
        if text.lower() == "/status":
            self._append("jarvis", str(self.runtime.status()))
            return
        if text.lower() == "/reminders":
            self.show_reminders()
            return
        if text.lower() == "/due":
            self.check_due_reminders()
            return
        if text.startswith("/plan ") or text.startswith("/run "):
            mode, request = text.split(" ", 1)
            self._start_task(lambda: self._plan_or_run(mode, request))
            return
        if self.runtime.chat is None:
            self._append("system", "No model is connected. Restart and provide a valid provider and API key.")
            return
        self._start_task(lambda: self.runtime.chat.respond(self.session_id, text))

    def _start_task(self, task, *, result_kind: str = "result") -> None:
        self._set_busy(True)
        def worker() -> None:
            try:
                value = task()
                self.events.put((result_kind, value))
            except (ProviderError, PlanValidationError, ValueError) as exc:
                self.events.put(("error", str(exc)))
            except Exception:
                self.runtime.logger.exception("Desktop task failed")
                self.events.put(("error", "The request failed. Check the local JARVIS log for details."))
        threading.Thread(target=worker, daemon=True).start()

    def _confirm_from_worker(self, title: str, detail: str) -> bool:
        response: list[bool] = []
        completed = threading.Event()
        def ask() -> None:
            response.append(messagebox.askyesno(title, detail, parent=self.root))
            completed.set()
        self.root.after(0, ask)
        completed.wait(timeout=180)
        return bool(response and response[0])

    def _plan_or_run(self, mode: str, request: str) -> str:
        if self.runtime.planner is None:
            raise ProviderError("Connect a model provider before using planning.")
        plan = self.runtime.planner.propose(request)
        lines = [f"{plan.title}\n{plan.summary}"]
        if plan.needs_clarification:
            return "\n".join(lines + [plan.clarification_question])
        if not plan.steps:
            return "\n".join(lines + ["No registered capability can perform this request. Nothing was done."])
        for i, step in enumerate(plan.steps, 1):
            lines.append(f"{i}. {step.purpose} — {step.tool} {step.arguments}")
        if mode == "/plan":
            return "\n".join(lines + ["Proposal only. No actions were executed."])
        for step in plan.steps:
            if step.permission == "read":
                result = self.runtime.execution.execute(step.tool, step.arguments)
            else:
                detail = (
                    f"JARVIS requests approval for this exact action:\n\n"
                    f"Tool: {step.tool}\nPurpose: {step.purpose}\nArguments: {step.arguments}\n\n"
                    "Approve this one action?"
                )
                if not self._confirm_from_worker("Approve JARVIS action", detail):
                    return "\n".join(lines + ["Cancelled. No further actions were run."])
                token = self.runtime.approvals.approve(step.tool, step.arguments)
                result = self.runtime.execution.execute(step.tool, step.arguments, approval_token=token)
            if not result.ok:
                return "\n".join(lines + [f"Action not completed: {result.error}"])
            lines.append(f"Completed {step.tool}: {result.value}")
        return "\n".join(lines + ["Requested plan finished."])

    def listen(self) -> None:
        if not self.voice.input_available:
            self._append("system", "Voice input is not installed. See requirements-voice.txt.")
            return
        self._append("system", "Listening now. This is a one-time recording; audio is sent to Google for transcription.")
        self._start_task(self.voice.listen, result_kind="voice_text")

    def _drain_events(self) -> None:
        try:
            while True:
                kind, value = self.events.get_nowait()
                self._set_busy(False)
                if kind == "voice_text":
                    self.message.set(str(value))
                    self.send()
                else:
                    self._append("jarvis" if kind == "result" else "system", str(value))
                    if kind == "result" and self.speak_replies.get() and self.voice.output_available:
                        threading.Thread(target=self._speak_safely, args=(str(value),), daemon=True).start()
        except queue.Empty:
            pass
        self.root.after(100, self._drain_events)

    def _speak_safely(self, text: str) -> None:
        try:
            self.voice.speak(text)
        except VoiceUnavailable as exc:
            self.events.put(("error", str(exc)))

    def new_chat(self) -> None:
        self.session_id = uuid.uuid4().hex
        self._append("system", "Started a fresh conversation. Earlier sessions remain stored locally.")

    def _format_reminders(self, items: list[dict[str, object]], *, due_only: bool = False) -> str:
        if not items:
            return "No reminders are currently due." if due_only else "No active reminders."
        heading = "Reminders due:" if due_only else "Active reminders:"
        lines = [heading]
        for item in items:
            lines.append(f"#{item['id']} — {item['title']} — due {item['due_at']}")
        return "\\n".join(lines)

    def show_reminders(self) -> None:
        self._start_task(
            lambda: self._format_reminders(self.runtime.reminders.list()),
            result_kind="result",
        )

    def check_due_reminders(self) -> None:
        self._start_task(
            lambda: self._format_reminders(self.runtime.reminders.due(), due_only=True),
            result_kind="result",
        )

    def show_help(self) -> None:
        self._append("system", "Chat normally. /plan <request> previews a safe plan. /run <request> asks for separate approval before each side effect. /status shows runtime status. /reminders lists active reminders; /due checks overdue reminders. /new starts a fresh session. Arbitrary shell/code execution is disabled.")

    def _close(self) -> None:
        self.root.destroy()


def main() -> int:
    root = tk.Tk()
    JarvisDesktop(root)
    root.mainloop()
    return 0
