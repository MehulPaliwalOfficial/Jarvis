"""Read-only web search using DuckDuckGo's HTML results endpoint."""
from __future__ import annotations

from html.parser import HTMLParser
from urllib.parse import parse_qs, quote_plus, urlparse
from urllib.request import Request, urlopen


class SearchError(RuntimeError):
    pass


class _ResultsParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.items: list[dict[str, str]] = []
        self._current: dict[str, str] | None = None
        self._target: str | None = None

    def handle_starttag(self, tag: str, attrs) -> None:
        attributes = dict(attrs)
        classes = set((attributes.get("class") or "").split())
        if tag == "a" and "result__a" in classes:
            self._current = {"title": "", "url": attributes.get("href", ""), "snippet": ""}
            self._target = "title"
        elif "result__snippet" in classes and self._current is not None:
            self._target = "snippet"

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self._current is not None and self._target == "title":
            self._target = None
        if tag in {"div", "td"} and self._current is not None and self._current["title"]:
            self.items.append(self._current)
            self._current = None
            self._target = None

    def handle_data(self, data: str) -> None:
        if self._current is not None and self._target in {"title", "snippet"}:
            self._current[self._target] += data


def _normalise_result_url(value: str) -> str:
    parsed = urlparse(value)
    if parsed.hostname and parsed.hostname.endswith("duckduckgo.com") and parsed.path == "/l/":
        value = parse_qs(parsed.query).get("uddg", [""])[0]
        parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        return ""
    return value


def search_web(query: str, limit: int = 5) -> list[dict[str, str]]:
    term = query.strip()
    if not term or len(term) > 300:
        raise ValueError("Search query must contain 1-300 characters.")
    safe_limit = max(1, min(int(limit), 5))
    request = Request(
        "https://html.duckduckgo.com/html/?q=" + quote_plus(term),
        headers={"User-Agent": "JARVIS-Assistant/0.1 (read-only search)"},
    )
    try:
        with urlopen(request, timeout=8) as response:
            payload = response.read(1_000_001)
    except Exception:
        raise SearchError("Web search is temporarily unavailable.") from None
    if len(payload) > 1_000_000:
        raise SearchError("Search provider returned an oversized response.")
    parser = _ResultsParser()
    parser.feed(payload.decode("utf-8", errors="replace"))
    results = []
    seen: set[str] = set()
    for item in parser.items:
        url = _normalise_result_url(item["url"])
        title = " ".join(item["title"].split())[:300]
        snippet = " ".join(item["snippet"].split())[:600]
        if url and title and url not in seen:
            seen.add(url)
            results.append({"title": title, "url": url, "snippet": snippet})
        if len(results) >= safe_limit:
            break
    return results
