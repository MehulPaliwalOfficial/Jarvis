import os


class Generator:
    def create_project(self, plan, architecture):
        base_path = f"Data/GeneratedProjects/{plan['name']}"
        os.makedirs(base_path, exist_ok=True)

        for file in architecture["files"]:
            file_path = os.path.join(base_path, file)

            with open(file_path, "w") as f:
                f.write(self.generate_content(file, plan))

        return base_path

    def generate_content(self, file, plan):
        if file.endswith(".html"):
            return f"<h1>{plan['goal']}</h1>"

        if file.endswith(".css"):
            return "body { margin:0; font-family:sans-serif; }"

        if file.endswith(".js"):
            return "console.log('App Initialized');"

        if file.endswith(".py"):
            return f"# {plan['goal']}\nprint('Running AIStudio Project')"

        return ""