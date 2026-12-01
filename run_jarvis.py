"""Launch JARVIS desktop UI (default) or terminal interface (--cli)."""
import sys


if __name__ == "__main__":
    if "--cli" in sys.argv[1:]:
        from jarvis_core.cli import main
    else:
        from jarvis_core.desktop import main
    raise SystemExit(main())
