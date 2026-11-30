class Reasoner:
    def analyze_code(self, code, output):
        issues = []

        if "Traceback" in output:
            issues.append("runtime_error")

        if "NameError" in output:
            issues.append("undefined_variable")

        if "SyntaxError" in output:
            issues.append("syntax_issue")

        if code.strip() == "":
            issues.append("empty_code")

        return issues

    def suggest_fix(self, code, issues):
        if "undefined_variable" in issues:
            code = "x = 10\n" + code

        if "syntax_issue" in issues:
            code = code.replace(";;", ";")

        if "runtime_error" in issues:
            code += "\nprint('Handled runtime issue')"

        if "empty_code" in issues:
            code = "print('Auto-generated working code')"

        return code