"""Optional LLM integration: summarise a bug report.

If ANTHROPIC_API_KEY is set, the Anthropic Messages API is called. Otherwise a simple
rule-based fallback is used, so the app and tests work with no key.
"""
import json
import os
import urllib.request


def _fallback(title: str, description: str) -> str:
    first = (description or "").strip().split(".")[0][:140]
    return f"{title}: {first}" if first else title


def summarize_bug(title: str, description: str) -> dict:
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        return {"summary": _fallback(title, description), "source": "rule-based"}

    body = json.dumps({
        "model": os.getenv("ANTHROPIC_MODEL", "claude-haiku-5-5"),
        "max_tokens": 150,
        "messages": [{"role": "user",
                      "content": f"Summarise this bug report in one sentence.\nTitle: {title}\n{description}"}],
    }).encode()
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages", data=body,
        headers={"content-type": "application/json", "x-api-key": key,
                 "anthropic-version": "2023-06-01"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.load(resp)
        text = "".join(b.get("text", "") for b in data.get("content", []))
        return {"summary": text.strip(), "source": "llm"}
    except Exception:
        return {"summary": _fallback(title, description), "source": "rule-based"}
