import re


class CommandProcessor:
    def __init__(self, file_manager):
        self.fm = file_manager

        self.locations = [
            "desktop", "downloads", "documents",
            "pictures", "music", "videos"
        ]

    # -----------------------------
    # 🚀 MAIN ENTRY
    # -----------------------------
    def process(self, command: str):
        cmd = command.lower().strip()

        intent = self._detect_intent(cmd)

        if not intent:
            return "❌ Sorry, I didn't understand that."

        if intent == "create":
            return self._handle_create(cmd)

        elif intent == "read":
            return self._handle_read(cmd)

        elif intent == "write":
            return self._handle_write(command)

        elif intent == "append":
            return self._handle_append(command)

        elif intent == "delete":
            return self._handle_delete(cmd)

        elif intent == "list":
            return self._handle_list(cmd)

        elif intent == "search":
            return self._handle_search(cmd)

        return "❌ Command not supported yet."

    # -----------------------------
    # 🧠 INTENT DETECTION
    # -----------------------------
    def _detect_intent(self, cmd):
        if any(x in cmd for x in ["create", "make", "new file"]):
            return "create"

        if any(x in cmd for x in ["read", "open file", "show file"]):
            return "read"

        if any(x in cmd for x in ["write", "overwrite"]):
            return "write"

        if any(x in cmd for x in ["append", "add to file"]):
            return "append"

        if any(x in cmd for x in ["delete", "remove"]):
            return "delete"

        if any(x in cmd for x in ["list", "show files", "what files"]):
            return "list"

        if any(x in cmd for x in ["search", "find"]):
            return "search"

        return None

    # -----------------------------
    # 🧩 ENTITY EXTRACTION
    # -----------------------------
    def _extract_filename(self, cmd):
        match = re.search(r'([\w\-. ]+\.\w+)', cmd)
        return match.group(1).strip() if match else None

    def _extract_location(self, cmd):
        for loc in self.locations:
            if loc in cmd:
                return loc
        return None

    def _extract_content(self, original_cmd):
        # Preserve original case for content
        match = re.search(r'write (.+?) to', original_cmd, re.IGNORECASE)
        if match:
            return match.group(1)

        match = re.search(r'append (.+?) to', original_cmd, re.IGNORECASE)
        if match:
            return match.group(1)

        return "Hello from Jarvis"

    def _build_path(self, filename, location):
        if not filename:
            return None

        return f"{location}/{filename}" if location else filename

    # -----------------------------
    # ⚙️ HANDLERS
    # -----------------------------
    def _handle_create(self, cmd):
        filename = self._extract_filename(cmd)
        location = self._extract_location(cmd)

        if not filename:
            return "❌ Please specify a filename"

        path = self._build_path(filename, location)
        return self.fm.create_file(path)

    def _handle_read(self, cmd):
        filename = self._extract_filename(cmd)
        location = self._extract_location(cmd)

        if not filename:
            return "❌ Please specify a filename"

        path = self._build_path(filename, location)
        return self.fm.read_file(path)

    def _handle_write(self, original_cmd):
        filename = self._extract_filename(original_cmd.lower())
        location = self._extract_location(original_cmd.lower())
        content = self._extract_content(original_cmd)

        if not filename:
            return "❌ Please specify a filename"

        path = self._build_path(filename, location)
        return self.fm.write_file(path, content)

    def _handle_append(self, original_cmd):
        filename = self._extract_filename(original_cmd.lower())
        location = self._extract_location(original_cmd.lower())
        content = self._extract_content(original_cmd)

        if not filename:
            return "❌ Please specify a filename"

        path = self._build_path(filename, location)
        return self.fm.append_file(path, content)

    def _handle_delete(self, cmd):
        filename = self._extract_filename(cmd)
        location = self._extract_location(cmd)

        if not filename:
            return "❌ Please specify a filename"

        path = self._build_path(filename, location)
        result = self.fm.delete_file(path)

        if result == "CONFIRM_DELETE":
            confirm = input("⚠️ Confirm delete? (yes/no): ")
            if confirm.lower() in ["yes", "y"]:
                return self.fm.delete_file(path, force=True)
            return "Delete cancelled"

        return result

    def _handle_list(self, cmd):
        location = self._extract_location(cmd)

        path = location if location else "."
        return self.fm.list_files(path)

    def _handle_search(self, cmd):
        match = re.search(r'search (.+)', cmd)
        keyword = match.group(1) if match else None

        if not keyword:
            return "❌ Please provide a keyword"

        return self.fm.search_files(keyword)