class Critic:
    def evaluate(self, output):
        if "Traceback" in output:
            return {"status": "fail", "reason": "Runtime crash"}

        if "Error" in output:
            return {"status": "fail", "reason": output}

        if output.strip() == "":
            return {"status": "fail", "reason": "No output"}

        return {"status": "success", "reason": "Valid execution"}