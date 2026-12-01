from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from jarvis_core.planning import ActionPlanner, PlanValidationError
from jarvis_core.security import Permission
from jarvis_core.tools import ToolRegistry, ToolSpec


class FakeProvider:
    name = "fake"
    model = "planner-test"

    def __init__(self, response: str) -> None:
        self.response = response
        self.prompt = ""

    def generate(self, messages, *, system_prompt: str) -> str:
        self.prompt = system_prompt
        return self.response


def payload(**overrides):
    data = {
        "title": "Read system status",
        "summary": "Check the current system status.",
        "needs_clarification": False,
        "clarification_question": "",
        "steps": [{"tool": "system.status", "purpose": "Read current status", "arguments": {}}],
    }
    data.update(overrides)
    return json.dumps(data)


class ActionPlannerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tools = ToolRegistry()
        self.tools.register(ToolSpec("system.status", "Read system status", Permission.READ, lambda: {}))

    def test_valid_plan_is_returned_without_tool_execution(self) -> None:
        called = []
        registry = ToolRegistry()
        registry.register(ToolSpec("system.status", "Read system status", Permission.READ, lambda: called.append(True)))
        planner = ActionPlanner(FakeProvider(payload()), registry)
        plan = planner.propose("Check system status")
        self.assertEqual(plan.steps[0].tool, "system.status")
        self.assertEqual(called, [])

    def test_unregistered_tool_is_rejected(self) -> None:
        bad = payload(steps=[{"tool": "shell.run", "purpose": "Run command", "arguments": {}}])
        with self.assertRaises(PlanValidationError):
            ActionPlanner(FakeProvider(bad), self.tools).propose("Do something")

    def test_clarification_plan_has_no_steps(self) -> None:
        response = payload(needs_clarification=True, clarification_question="Which file?", steps=[])
        plan = ActionPlanner(FakeProvider(response), self.tools).propose("Open my file")
        self.assertTrue(plan.needs_clarification)
        self.assertEqual(plan.steps, ())

    def test_clarification_with_steps_is_rejected(self) -> None:
        response = payload(needs_clarification=True, clarification_question="Which file?")
        with self.assertRaises(PlanValidationError):
            ActionPlanner(FakeProvider(response), self.tools).propose("Open my file")

    def test_invalid_json_is_rejected(self) -> None:
        with self.assertRaises(PlanValidationError):
            ActionPlanner(FakeProvider("not json"), self.tools).propose("Make a plan")

    def test_empty_request_is_rejected_before_provider_call(self) -> None:
        provider = FakeProvider(payload())
        with self.assertRaises(ValueError):
            ActionPlanner(provider, self.tools).propose("  ")
        self.assertEqual(provider.prompt, "")


if __name__ == "__main__":
    unittest.main()
