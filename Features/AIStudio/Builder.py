from Features.AIStudio.Planner import Planner
from Features.AIStudio.Architect import Architect
from Features.AIStudio.Generator import Generator
from Features.AIStudio.Improver import Improver
from Features.AIStudio.Memory import Memory
from Features.AIStudio.Intelligence import Intelligence
from Features.AIStudio.Executor import Executor
from Features.AIStudio.Critic import Critic
from Features.AIStudio.LoopEngine import LoopEngine


class AIStudio:
    def __init__(self):
        self.intelligence = Intelligence()
        self.planner = Planner()
        self.architect = Architect()
        self.generator = Generator()
        self.improver = Improver()
        self.memory = Memory()

        self.executor = Executor()
        self.critic = Critic()
        self.loop = LoopEngine(self.executor, self.critic, self.improver)

    def build(self, prompt: str):
        print("🧠 Understanding...")
        intel = self.intelligence.analyze(prompt)

        print("📋 Planning...")
        plan = self.planner.create_plan(prompt, intel)

        print("🏗️ Designing...")
        arch = self.architect.design(plan)

        print("⚙️ Generating...")
        path = self.generator.create_project(plan, arch)

        print("🔁 Autonomous Engineering Loop...")
        self.loop.run(path)

        print("💾 Learning...")
        self.memory.save_project(plan, arch, path)

        return f"🚀 AIStudio completed: {path}"