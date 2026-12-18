"""Call Mi:dm K 3.0 Pro through the OpenRouter Chat Completions API."""
import json
import subprocess

MODEL = "kt/midm-k-3.0-pro"
COMPLETIONS_URL = "https://openrouter.ai/api/v1/chat/completions"


class OpenRouterError(Exception):
    pass


def complete(key, payload, timeout=60):
    response = subprocess.run(
        ["curl", "--disable", "--silent", "--show-error", "--max-time", str(timeout),
         "--header", "@-", "--header", "Content-Type: application/json",
         "--data-binary", json.dumps(payload), "--write-out", "\n%{http_code}",
         COMPLETIONS_URL],
        input=f"Authorization: Bearer {key}\n", text=True, capture_output=True,
        check=True, timeout=timeout + 5,
    )
    body, _, status = response.stdout.rpartition("\n")
    if status != "200":
        raise OpenRouterError(status)
    return json.loads(body)
