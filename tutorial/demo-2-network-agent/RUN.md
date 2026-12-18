# Tutorial · Diagnose an Incident and Recover with Approval

Use a store Wi-Fi incident to see how Mi:dm K 3.0 Pro selects tools, how the application sends HTTP requests to a mock API, and how approval controls a simulated configuration change. The demo itself has a Korean interface.

## 1. Start the demo

Use Python 3.10 or later and install `curl`. Set `OPENROUTER_API_KEY` in the environment used to start the server. [OpenRouter API keys](https://openrouter.ai/settings/keys)

Run the server from the `tutorial/demo-2-network-agent/` directory.

```bash
python3 src/server.py
```

## 2. Inspect diagnostic calls

1. Open the [local web app](http://127.0.0.1:8781/) and click the button to start diagnostics.
2. In the trace panel, compare the available tools with the ones Mi:dm selects at each step.
3. Inspect the mock tool responses. Identify which response provides the current channel, channel utilization, packet loss, and latency.
4. If the model proposes a change, check the current and proposed channels in the approval panel.

## 3. Approve the change and verify the result

1. Click the button to approve and apply the change. The UI shows the request being accepted, the device settings being applied, the terminal reconnecting, and the network being measured again.
2. In the verification panel, compare packet loss and latency before and after the change. Check whether the payment terminal reconnected to the network.
3. In the trace, compare the channel applied by `change_wifi_channel` with the channel reported by `verify_recovery`.

When the mock router changes from channel 6 to 11, the simulated packet loss drops from **18.2% to 0.1%**, and average latency drops from **186 ms to 12 ms**.

## 4. Try declining approval

Reload the page and start another diagnosis. If the model proposes a change, decline approval this time. Check that the UI reports the change was canceled and that the trace shows no configuration or follow-up measurement calls. If the model recommends holding instead, the run ends with a request for further investigation.

## Follow the requests in the code

| Step | Code to inspect |
|---|---|
| Select a tool | `ask_midm` in [server.py](./src/server.py) passes the tools available at the current step and sets `tool_choice`. |
| Execute the request | [network_api/client.py](./src/network_api/client.py) calls `/mock/<tool-name>`. [network_api/mock.py](./src/network_api/mock.py) returns synthetic observations or the applied setting. |
| Explain the result | `ask_midm` sends the HTTP responses back to the model in messages with the `tool` role. |
| Enforce approval | The `/api/step` handler checks approval and the approved channel before the change step. |
| Inspect prompts and model requests | [prompts.py](./src/prompts.py) defines the instructions. [openrouter_client.py](./src/openrouter_client.py) sends the requests to OpenRouter. |

To experiment with different channel utilization or measurement values, edit `MOCK_RF_ENVIRONMENT` in [network_api/mock.py](./src/network_api/mock.py) and restart the server.
