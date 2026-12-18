"""Request structured responses from Mi:dm K 3.0 Pro."""
import json
from urllib.error import HTTPError
from urllib.request import Request, urlopen

MODEL = "kt/midm-k-3.0-pro"
COMPLETIONS_URL = "https://openrouter.ai/api/v1/chat/completions"


def ask_model(key, instructions, data, *, stage):
    body = json.dumps({
        "model": MODEL,
        "messages": [
            {"role": "system", "content": instructions},
            {"role": "user", "content": json.dumps(data, ensure_ascii=False)},
        ],
        "response_format": {"type": "json_object"},
        "max_tokens": 4096,
    }).encode()
    request = Request(COMPLETIONS_URL, data=body, headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json",
    })
    try:
        with urlopen(request, timeout=180) as response:
            result = json.load(response)
    except HTTPError as error:
        try:
            details = json.load(error).get("error", {})
        except (ValueError, AttributeError):
            details = {}
        metadata = details.get("metadata") or {}
        retry_after = error.headers.get("Retry-After")
        fragments = [
            str(details.get("message", "")).replace(key, "[redacted]"),
            metadata.get("provider_name"),
            metadata.get("limit_source"),
            f"Retry-After {retry_after}" if retry_after else None,
        ]
        detail = " / ".join(" ".join(str(part).split())[:360] for part in fragments if part)
        suffix = f" — {detail}" if detail else ""
        raise RuntimeError(f"{stage} 단계에서 OpenRouter HTTP {error.code}{suffix}") from None
    if not result.get("choices"):
        raise RuntimeError("OpenRouter가 완료 응답을 반환하지 않았습니다.")
    return json.loads(result["choices"][0]["message"]["content"]), {
        field: result.get(field) for field in ("id", "model", "usage")
    }
