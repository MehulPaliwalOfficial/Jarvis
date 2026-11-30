"""Small standard-library HTTP helper for model APIs."""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

from .base import ProviderError


def post_json(url: str, payload: dict[str, Any], headers: dict[str, str], timeout: float = 45.0) -> dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(url, data=body, headers={**headers, "Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            parsed = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        # Do not echo response bodies: providers can include request metadata.
        if exc.code in {401, 403}:
            raise ProviderError("The model provider rejected the API key or permissions.") from None
        if exc.code == 429:
            raise ProviderError("The model provider rate limit was reached. Try again shortly.") from None
        if exc.code >= 500:
            raise ProviderError("The model provider is temporarily unavailable.") from None
        raise ProviderError(f"The model provider returned HTTP {exc.code}.") from None
    except (urllib.error.URLError, TimeoutError):
        raise ProviderError("Could not reach the model provider. Check your connection.") from None
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise ProviderError("The model provider returned an unreadable response.") from None
    if not isinstance(parsed, dict):
        raise ProviderError("The model provider returned an unexpected response.")
    return parsed
