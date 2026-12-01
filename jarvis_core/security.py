"""Default-deny execution policy for JARVIS tools.

The language model must never be treated as an authority. Tool permissions are
checked by this module independently of model output.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Permission(str, Enum):
    READ = "read"
    WRITE = "write"
    EXTERNAL = "external"
    DEVICE = "device"
    EXECUTE = "execute"


@dataclass(frozen=True, slots=True)
class PolicyDecision:
    allowed: bool
    requires_confirmation: bool
    reason: str


class SecurityPolicy:
    """Allow reads, require explicit confirmation for side effects, deny execution."""

    def evaluate(self, permission: Permission, *, confirmed: bool = False) -> PolicyDecision:
        if permission is Permission.READ:
            return PolicyDecision(True, False, "Read-only operation permitted.")

        if permission is Permission.EXECUTE:
            return PolicyDecision(
                False, False,
                "Arbitrary code or shell execution is disabled until a sandbox exists.",
            )

        if not confirmed:
            return PolicyDecision(
                False, True,
                f"The {permission.value} operation needs explicit user confirmation.",
            )

        return PolicyDecision(
            True, False, f"User confirmed the {permission.value} operation."
        )
