"""Minimal safe launcher while model and desktop adapters are developed."""
from __future__ import annotations

from dataclasses import asdict

from .runtime import JarvisRuntime


def main() -> int:
    runtime = JarvisRuntime()
    status = runtime.status()

    print(f"\n{status.name} runtime v{status.version}")
    print("Foundation online. Tool execution is permission-gated.")
    print("No model provider is connected yet; this build is a runtime foundation.")
    print("Commands: /help, /status, /tools, /quit")

    while True:
        try:
            command = input("\nYou > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nJARVIS session ended.")
            return 0

        if not command:
            continue
        if command.lower() in {"/quit", "/exit"}:
            print("JARVIS session ended.")
            return 0
        if command.lower() == "/help":
            print("Use /status to inspect the runtime, /tools to list registered tools, or /quit to exit.")
        elif command.lower() == "/status":
            for key, value in asdict(runtime.status()).items():
                print(f"{key}: {value}")
        elif command.lower() == "/tools":
            tools = runtime.tools.describe()
            print("No capabilities registered yet." if not tools else tools)
        else:
            print("The language-model adapter is not connected in this foundation build.")
            runtime.logger.info("Received input while no model provider is configured.")

