import json
import os
import subprocess
from secrets import token_urlsafe
from threading import Lock
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from network_api.client import TOOL_PATH_PREFIX, call_tool
from network_api.mock import BASELINE_CHANNEL, mock_result
from openrouter_client import MODEL, OpenRouterError, complete
from prompts import CUSTOMER_REPORT, PROGRESS_PROMPT, QUESTIONS, SYSTEM_PROMPT, TOOL_RESULT_PROMPT

PAGE = Path(__file__).with_name("index.html")
HOST = "127.0.0.1"
PORT = 8781
BASE_URL = f"http://{HOST}:{PORT}"
MOCK_TOKEN = token_urlsafe(32)
RUNS = {}
CHANGE_TOOL = "change_wifi_channel"
VERIFY_TOOL = "verify_recovery"
PROGRESS_FACTS = {
    1: {"change_request": "접수됨", "router_configuration": "적용 대기 중"},
    2: {"router_configuration": "적용 확인", "payment_terminal": "재연결 대기 중"},
    3: {"payment_terminal": "네트워크 재연결 확인", "network_measurement": "재측정 중"},
    4: {"network_measurement": "재측정 완료", "final_assessment": "작성 중"},
}
TOOLS = {
    "get_router_logs": "관리 공유기의 무선 연결 해제 이벤트를 조회합니다.",
    "get_billing_status": "고객 회선의 청구 상태 및 미납에 따른 정지 여부를 조회합니다.",
    "get_regional_outage": "매장이 속한 지역의 통신망 장애 알림을 조회합니다.",
    "get_customer_network": "고객 신고의 첫 조사에 필요한 가입 회선, 관리 장비, 지역망 장애 알림 및 최근 장애 이력을 한 번에 조회합니다.",
    "get_line_metrics": "관리 회선의 유선 링크 상태 및 오류 수를 조회합니다.",
    "get_planned_maintenance": "매장 지역의 예정 작업 및 점검 시간대를 조회합니다.",
    "diagnose_wifi": "회선 상태, 현재 Wi-Fi 채널, 혼잡 시간대, 패킷 손실률과 응답 시간을 함께 진단합니다.",
    "get_payment_terminal_status": "카드 결제 단말의 네트워크 연결 여부를 조회합니다.",
    "get_channel_occupancy": "매장 2.4GHz 채널 후보별 사용률과 현재 적용 채널을 조회합니다.",
    "compare_recovery_options": "채널 변경과 장비 재부팅의 예상 영향 범위를 비교합니다. 채널 혼잡도도 함께 반환합니다.",
    "get_router_configuration": "현재 공유기의 장비 ID, Wi-Fi 대역 및 적용 채널을 조회합니다.",
    VERIFY_TOOL: "설정 변경 뒤 적용 채널, 전후 네트워크 지표와 카드 결제 단말 연결을 함께 재진단합니다.",
    CHANGE_TOOL: "고객이 승인한 공유기 채널을 적용하고 실제 적용값을 반환합니다.",
}


def available_tools(stage):
    return {
        name: description for name, description in TOOLS.items()
        if (name != CHANGE_TOOL or stage == 3) and (name != VERIFY_TOOL or stage == 4)
    }


def publish_progress(run, phase):
    run["operation_phase"] = phase
    key = os.getenv("OPENROUTER_API_KEY")
    if not key:
        return
    try:
        result = complete(key, {
            "model": MODEL,
            "messages": [
                {"role": "system", "content": PROGRESS_PROMPT},
                {"role": "user", "content": json.dumps(PROGRESS_FACTS[phase], ensure_ascii=False)},
            ],
            "max_tokens": 500,
        }, timeout=10)
        content = result["choices"][0]["message"]["content"]
        if isinstance(content, str) and content.strip() and result.get("id"):
            run["operation_notice"] = {"phase": phase, "text": content.strip(), "id": result["id"]}
    except (OpenRouterError, subprocess.SubprocessError, OSError, ValueError, KeyError, IndexError, TypeError):
        # The confirmed state remains available if the narration request fails.
        return

def ask_midm(key, stage, run_id, run):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": CUSTOMER_REPORT
         + "이전 도구 결과: " + json.dumps(run["observations"], ensure_ascii=False)
         + "\n" + QUESTIONS[stage]
         + (f"\n고객이 승인한 채널: {run['target_channel']}" if stage == 3 else "")},
    ]
    payload = {"model": MODEL, "messages": messages, "max_tokens": 1500}
    available = available_tools(stage)
    tools = [{"type": "function", "function": {
        "name": name, "description": description,
        "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
    }} for name, description in available.items()]
    if run["pending"] is None:
        first = complete(key, {**payload, "tools": tools, "tool_choice": "required"})
        calls = first["choices"][0]["message"].get("tool_calls") or []
        names = [call["function"]["name"] for call in calls]
        if len(names) > len(available) or len(set(names)) != len(names):
            raise ValueError("Invalid tool call count")
        if any(name not in available or json.loads(call["function"]["arguments"]) != {}
               for name, call in zip(names, calls)):
            raise ValueError("Unexpected tool call")
        required = {3: CHANGE_TOOL, 4: VERIFY_TOOL}.get(stage)
        if required and required not in names:
            followup = complete(key, {
                **payload,
                "tools": [tool for tool in tools if tool["function"]["name"] == required],
                "tool_choice": "required",
            })
            selected = followup["choices"][0]["message"].get("tool_calls") or []
            if (len(selected) != 1 or selected[0]["function"]["name"] != required
                    or json.loads(selected[0]["function"]["arguments"]) != {}):
                raise ValueError("Required evidence tool not returned")
            calls = [*calls, selected[0]]
        if not calls:
            raise ValueError("No tool call returned")
        if required:
            # Run the state-changing operation before supplementary reads.
            calls.sort(key=lambda call: call["function"]["name"] != required)
        entries = []
        for call in calls:
            name = call["function"]["name"]
            path = TOOL_PATH_PREFIX + name
            observation = call_tool(BASE_URL, path, run_id, MOCK_TOKEN)
            entries.append({"tool_name": name, "tool_call_id": call["id"],
                            "mock_path": path, "tool": observation})
        run["pending"] = (calls, entries)
    calls, entries = run["pending"]
    messages.append({"role": "assistant", "content": None, "tool_calls": calls})
    messages.extend({"role": "tool", "tool_call_id": entry["tool_call_id"],
                     "content": json.dumps(entry["tool"], ensure_ascii=False)}
                    for entry in entries)
    messages.append({"role": "user", "content": TOOL_RESULT_PROMPT})
    result = complete(key, {**payload, "tools": tools, "tool_choice": "none"})
    reply = result["choices"][0]["message"]["content"]
    if not isinstance(reply, str) or not reply.strip():
        raise ValueError("Empty model response")
    reply = reply.strip()
    action = None
    target_channel = None
    if stage == 2:
        decision, _, reply = reply.partition("\n")
        parts = decision.split()
        if parts == ["HOLD"] and reply.strip():
            action = "HOLD"
        elif len(parts) == 2 and parts[0] == "CHANGE" and parts[1].isascii() and parts[1].isdigit() and reply.strip():
            target_channel = int(parts[1])
            observed = {candidate["channel"]: candidate["utilization_pct"]
                        for entry in entries for candidate in entry["tool"].get("channel_candidates", [])}
            current = run["channel"]
            if target_channel in observed and current in observed and observed[target_channel] < observed[current]:
                action = "CHANGE"
            else:
                action = "HOLD"
                target_channel = None
                reply = "현재 채널보다 혼잡도가 낮은 후보를 조회 결과에서 확인하지 못해 설정 변경을 보류합니다."
        else:
            raise ValueError("Invalid model decision")
    run["observations"].extend({entry["tool_name"]: entry["tool"]} for entry in entries)
    run["pending"] = None
    verification = next((entry["tool"] for entry in entries if entry["tool_name"] == VERIFY_TOOL), None)
    return {"calls": entries, "available_tools": list(available), "tool": verification,
            "operation_phase": run["operation_phase"], "operation_notice": run["operation_notice"], "reply": reply.strip(), "action": action, "target_channel": target_channel,
            "current_channel": run["channel"], "run_id": run_id,
            "model": result.get("model", MODEL), "id": result.get("id")}


class Handler(BaseHTTPRequestHandler):
    def send_content(self, status, body, content_type="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, status, payload):
        self.send_content(status, json.dumps(payload, ensure_ascii=False).encode())

    def do_GET(self):
        if self.path == "/":
            self.send_content(200, PAGE.read_bytes(), "text/html")
        elif self.path.startswith("/api/status/"):
            run = RUNS.get(self.path.removeprefix("/api/status/"))
            if run is None:
                self.send_json(404, {"error": "시연 세션이 종료됐습니다."})
                return
            self.send_json(200, {"operation_phase": run["operation_phase"],
                                 "operation_notice": run["operation_notice"]})
        else:
            self.send_error(404)

    def do_POST(self):
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if self.headers.get_content_type() != "application/json" or not 0 < size <= 1024:
                raise ValueError
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise ValueError
        except ValueError:
            self.send_json(400, {"error": "잘못된 요청입니다."})
            return
        run_id = data.get("run_id")
        run = RUNS.get(run_id) if isinstance(run_id, str) else None
        if self.path.startswith(TOOL_PATH_PREFIX):
            if self.headers.get("X-Mock-Token") != MOCK_TOKEN or run is None:
                self.send_json(403, {"error": "Mock API 내부 호출만 허용됩니다."})
                return
            stage = run["stage"]
            name = self.path.removeprefix(TOOL_PATH_PREFIX)
            if stage >= len(QUESTIONS) or name not in available_tools(stage):
                self.send_json(409, {"error": "현재 단계의 도구가 아닙니다."})
                return
            self.send_json(200, mock_result(name, run, publish_progress))
            return
        if self.path != "/api/step":
            self.send_error(404)
            return
        stage = data.get("stage")
        if type(stage) is not int or not 0 <= stage < len(QUESTIONS):
            self.send_json(400, {"error": "잘못된 단계 요청입니다."})
            return
        if stage >= 3 and data.get("approved") is not True:
            self.send_json(403, {"error": "고객 승인이 필요합니다."})
            return
        if stage == 0 and run_id is None:
            run_id = token_urlsafe(24)
            run = {"stage": 0, "channel": BASELINE_CHANNEL, "baseline_channel": BASELINE_CHANNEL, "target_channel": None, "operation_phase": 0, "operation_notice": None, "observations": [], "lock": Lock(),
                   "action": None, "pending": None, "last": None}
            RUNS[run_id] = run
        if run is None:
            self.send_json(409, {"error": "시연 세션이 종료됐습니다. 페이지를 새로고침해 주세요."})
            return
        key = os.getenv("OPENROUTER_API_KEY")
        if not key:
            self.send_json(503, {"error": "서버에 OPENROUTER_API_KEY 설정이 필요합니다."})
            return
        try:
            with run["lock"]:
                if stage >= 3 and (type(data.get("approved_channel")) is not int
                                   or data["approved_channel"] != run["target_channel"]):
                    self.send_json(403, {"error": "승인한 채널이 조치 제안과 일치하지 않습니다."})
                    return
                if stage == run["stage"] - 1 and run["last"] is not None:
                    self.send_json(200, run["last"])
                    return
                if run["stage"] != stage or (stage >= 3 and run["action"] != "CHANGE"):
                    self.send_json(409, {"error": "시연 단계 순서 또는 조치 권고를 확인해 주세요."})
                    return
                result = ask_midm(key, stage, run_id, run)
                if stage == 2:
                    run["action"] = result["action"]
                    run["target_channel"] = result["target_channel"]
                run["stage"] += 1
                run["last"] = result
        except OpenRouterError as error:
            self.send_json(502, {"error": f"OpenRouter 요청 실패 (HTTP {error}). 다시 시도해 주세요."})
        except (subprocess.SubprocessError, OSError):
            self.send_json(502, {"error": "OpenRouter 연결에 실패했습니다. 네트워크 연결 또는 인증서 설정을 확인해 주세요."})
        except (ValueError, KeyError, IndexError, TypeError) as error:
            self.log_error("Invalid model response at stage %d (%s)", stage, type(error).__name__)
            message = "검증 결과 또는 믿:음 안내를 받지 못했습니다. 재진단을 다시 시도해 주세요." if stage == 4 else "믿:음 응답을 받지 못했습니다. 다시 시도해 주세요."
            self.send_json(502, {"error": message})
        else:
            self.send_json(200, result)


if __name__ == "__main__":
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
