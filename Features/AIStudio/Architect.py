class Architect:
    def design(self, plan):
        if plan["domain"] == "web":
            return {
                "stack": "html-css-js",
                "files": ["index.html", "style.css", "app.js"]
            }

        if plan["domain"] == "ai":
            return {
                "stack": "python-ai",
                "files": ["main.py", "model.py", "utils.py"]
            }

        return {
            "stack": "python-basic",
            "files": ["main.py"]
        }