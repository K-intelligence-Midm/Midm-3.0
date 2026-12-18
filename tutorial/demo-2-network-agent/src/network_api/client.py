"""Send tool requests to the network HTTP API."""
import json
from urllib.request import Request, urlopen

TOOL_PATH_PREFIX = "/mock/"


def call_tool(base_url, path, run_id, token):
    request = Request(
        base_url + path,
        json.dumps({"run_id": run_id}).encode(),
        {"Content-Type": "application/json", "X-Mock-Token": token},
    )
    with urlopen(request, timeout=40) as response:
        return json.load(response)
