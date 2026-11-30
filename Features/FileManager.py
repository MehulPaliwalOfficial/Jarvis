import os
from pathlib import Path


class FileManager:
    def __init__(self, safe_mode=True, base_dir=None):
        self.safe_mode = safe_mode
        self.base_dir = Path(base_dir) if base_dir else Path.cwd()

        # 🔥 Shortcut paths
        self.shortcuts = {
            "desktop": Path.home() / "Desktop",
            "downloads": Path.home() / "Downloads",
            "documents": Path.home() / "Documents",
            "pictures": Path.home() / "Pictures",
            "music": Path.home() / "Music",
            "videos": Path.home() / "Videos"
        }

    # -----------------------------
    # 🧠 INTERNAL: Resolve Path
    # -----------------------------
    def _resolve_path(self, file_path):
        try:
            path_str = str(file_path).replace("\\", "/").strip()

            # 🔥 Check shortcut usage
            for key, shortcut_path in self.shortcuts.items():
                if path_str.lower().startswith(key + "/"):
                    path_str = path_str.replace(key, str(shortcut_path), 1)
                    return Path(path_str).resolve()

            path = Path(path_str)

            # Relative path → attach base_dir
            if not path.is_absolute():
                path = self.base_dir / path

            return path.resolve()

        except Exception as e:
            raise Exception(f"Path resolve error: {e}")

    # -----------------------------
    # 📄 CREATE FILE
    # -----------------------------
    def create_file(self, file_path):
        try:
            path = self._resolve_path(file_path)

            if path.exists():
                return "⚠️ File already exists"

            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()

            return f"✅ File created: {path}"

        except Exception as e:
            return f"Create error: {e}"

    # -----------------------------
    # 📖 READ FILE
    # -----------------------------
    def read_file(self, file_path):
        try:
            path = self._resolve_path(file_path)

            if not path.exists():
                return "❌ File not found"

            with open(path, "r", encoding="utf-8") as f:
                return f.read()

        except Exception as e:
            return f"Read error: {e}"

    # -----------------------------
    # ✍️ WRITE FILE (overwrite)
    # -----------------------------
    def write_file(self, file_path, content):
        try:
            path = self._resolve_path(file_path)

            path.parent.mkdir(parents=True, exist_ok=True)

            with open(path, "w", encoding="utf-8") as f:
                f.write(content)

            return f"✅ Written to file: {path}"

        except Exception as e:
            return f"Write error: {e}"

    # -----------------------------
    # ➕ APPEND FILE
    # -----------------------------
    def append_file(self, file_path, content):
        try:
            path = self._resolve_path(file_path)

            path.parent.mkdir(parents=True, exist_ok=True)

            with open(path, "a", encoding="utf-8") as f:
                f.write(content)

            return f"✅ Appended to file: {path}"

        except Exception as e:
            return f"Append error: {e}"

    # -----------------------------
    # 🗑️ DELETE FILE (SAFE)
    # -----------------------------
    def delete_file(self, file_path, force=False):
        try:
            if self.safe_mode and not force:
                return "CONFIRM_DELETE"

            path = self._resolve_path(file_path)

            if not path.exists():
                return "❌ File not found"

            path.unlink()
            return f"🗑️ File deleted: {path}"

        except Exception as e:
            return f"Delete error: {e}"

    # -----------------------------
    # 🔍 SEARCH FILES
    # -----------------------------
    def search_files(self, keyword):
        try:
            results = []

            for root, dirs, files in os.walk(self.base_dir):
                for file in files:
                    if keyword.lower() in file.lower():
                        results.append(os.path.join(root, file))

            if not results:
                return "No files found"

            return "\n".join(results)

        except Exception as e:
            return f"Search error: {e}"

    # -----------------------------
    # 📂 LIST DIRECTORY
    # -----------------------------
    def list_files(self, dir_path="."):
        try:
            path = self._resolve_path(dir_path)

            if not path.exists():
                return "❌ Directory not found"

            items = os.listdir(path)

            if not items:
                return "📂 Empty directory"

            return "\n".join(items)

        except Exception as e:
            return f"List error: {e}"


# -----------------------------
# 🚀 STANDALONE TEST
# -----------------------------
if __name__ == "__main__":
    fm = FileManager(safe_mode=True)

    print("\n--- CREATE ---")
    print(fm.create_file("desktop/test.txt"))

    print("\n--- WRITE ---")
    print(fm.write_file("desktop/test.txt", "Hello from Jarvis\n"))

    print("\n--- APPEND ---")
    print(fm.append_file("desktop/test.txt", "Appending line...\n"))

    print("\n--- READ ---")
    print(fm.read_file("desktop/test.txt"))

    print("\n--- LIST DESKTOP ---")
    print(fm.list_files("desktop"))

    print("\n--- SEARCH ---")
    print(fm.search_files("test"))

    print("\n--- DELETE ---")
    result = fm.delete_file("desktop/test.txt")
    if result == "CONFIRM_DELETE":
        print("⚠️ Confirm delete? (yes/no)")
        confirm = input("> ")

        if confirm.lower() in ["yes", "y"]:
            print(fm.delete_file("desktop/test.txt", force=True))
        else:
            print("Delete cancelled")