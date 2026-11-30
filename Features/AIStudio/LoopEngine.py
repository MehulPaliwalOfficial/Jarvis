class LoopEngine:
    def __init__(self, executor, critic, improver):
        self.executor = executor
        self.critic = critic
        self.improver = improver

    def run(self, path, max_loops=5):
        last_output = ""

        for i in range(max_loops):
            print(f"🔁 Iteration {i+1}")

            output = self.executor.run(path)
            last_output = output

            review = self.critic.evaluate(output)

            print("🧾 Output:", output)
            print("🧠 Review:", review["status"])

            if review["status"] == "success":
                print("✅ Stable & working")
                return True

            print("🛠️ Reasoning + fixing...")
            self.improver.improve(path, last_output)

        print("⚠️ Could not fully stabilize")
        return False