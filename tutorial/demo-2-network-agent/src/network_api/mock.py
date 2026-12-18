"""Synthetic equipment responses and channel state for the local API."""
from time import sleep

BASELINE_CHANNEL = 6
MOCK_OPERATION_DELAY = 3
MOCK_RF_ENVIRONMENT = {
    1: {"utilization_pct": 48, "packet_loss_pct": 0.6, "avg_latency_ms": 28},
    6: {"utilization_pct": 91, "packet_loss_pct": 18.2, "avg_latency_ms": 186},
    11: {"utilization_pct": 19, "packet_loss_pct": 0.1, "avg_latency_ms": 12},
}


def mock_result(name, run, publish_progress):
    channel = run["channel"]
    candidates = [{"channel": number, "utilization_pct": metrics["utilization_pct"]}
                  for number, metrics in MOCK_RF_ENVIRONMENT.items()]
    supplementary = {
        "get_router_logs": {"device": "AP-01", "wifi_disconnects": "오후 시간대 집중"},
        "get_billing_status": {"line_suspended": False},
        "get_regional_outage": {"regional_outage": False},
        "get_line_metrics": {"line": "정상", "link_errors": 0},
        "get_planned_maintenance": {"scheduled": False},
        "get_payment_terminal_status": {"payment_terminal_connected": run.get("operation_phase", 0) >= 3},
        "get_channel_occupancy": {"current_channel": channel, "channel_candidates": candidates},
        "get_router_configuration": {"device": "AP-01", "band_ghz": 2.4, "channel": channel},
    }
    if name in supplementary:
        return supplementary[name]
    if name == "get_customer_network":
        return {"service": "매장 인터넷", "line_id": "DEMO-LINE-01", "device": "AP-01",
                "regional_outage": False, "recent_outages": []}
    if name == "diagnose_wifi":
        measured = MOCK_RF_ENVIRONMENT[channel]
        return {"line": "정상", "channel": channel,
                "congestion": "혼잡은 오후에 집중" if measured["utilization_pct"] >= 80 else "현재 혼잡도 낮음",
                "utilization_pct": measured["utilization_pct"],
                "packet_loss_pct": measured["packet_loss_pct"],
                "avg_latency_ms": measured["avg_latency_ms"]}
    if name == "compare_recovery_options":
        return {"current_channel": channel, "channel_candidates": candidates,
                "channel_change": "2.4GHz 연결만 잠시 끊김",
                "reboot": "모든 공유기 연결이 잠시 끊기며 채널 설정 유지"}
    if name == "change_wifi_channel":
        if run["operation_phase"] < 2:
            publish_progress(run, 1)
            sleep(MOCK_OPERATION_DELAY)
            run["channel"] = run["target_channel"]
            publish_progress(run, 2)
        return {"device": "AP-01", "previous_channel": run["baseline_channel"], "applied_channel": run["channel"]}
    if name != "verify_recovery":
        raise ValueError(f"Unsupported mock tool: {name}")
    recovered = run["channel"] != run["baseline_channel"]
    if recovered and run["operation_phase"] < 4:
        sleep(MOCK_OPERATION_DELAY)
        publish_progress(run, 3)
        sleep(MOCK_OPERATION_DELAY)
        publish_progress(run, 4)
    before = MOCK_RF_ENVIRONMENT[run["baseline_channel"]]
    measured = MOCK_RF_ENVIRONMENT[run["channel"]]
    return {"channel": run["channel"], "before_packet_loss_pct": before["packet_loss_pct"],
            "before_avg_latency_ms": before["avg_latency_ms"],
            "packet_loss_pct": measured["packet_loss_pct"],
            "avg_latency_ms": measured["avg_latency_ms"], "payment_terminal_connected": recovered}
