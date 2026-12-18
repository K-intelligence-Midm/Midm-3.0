# Hands-on Guide · Build a Tool-Using Network Recovery Agent

**Use case** · A store reports intermittent Wi-Fi. An agent queries the relevant systems, evaluates the observations, and proposes a response. A configuration change requires customer approval, followed by measurements to check the result.

Mi:dm K 3.0 Pro selects which tools to call from those offered at the current step. The application calls the selected tools over HTTP and passes the responses back to the model. A local mock HTTP API supplies synthetic equipment responses and maintains the simulated device state.

## What the model can do

| Task | Inputs to Mi:dm | Model output | Application responsibility |
|---|---|---|---|
| Gather diagnostic evidence | Customer report and available tools | Tool calls and an interpretation of the observations | Execute permitted HTTP requests and return the responses as tool messages |
| Propose an action | Current channel, candidate channel utilization, and potential impact | A proposed channel or a decision to hold, with a reason | Check the proposal against the observed data and wait for approval |
| Explain the result of an approved action | Approved channel, configuration response, and follow-up measurements | An explanation of what was applied and what changed | Verify the approval, update the mock device, and collect follow-up measurements |

## Walk through a tool call

1. **Offer tools that fit the current step.** Give Mi:dm the Wi-Fi complaint and the tools available during diagnosis. A tool the model can select is `diagnose_wifi`.
2. **Execute the selected tool and return its observations.** For that selection, the application sends `POST /mock/diagnose_wifi`. The mock response for the initial channel includes the following fields.

   ```json
   {"channel": 6, "utilization_pct": 91, "packet_loss_pct": 18.2, "avg_latency_ms": 186}
   ```

3. **Keep the approval gate in the application.** Compare the diagnostic response with the proposed action in the trace. The application checks the approved channel before exposing the change tool. After the change, compare the applied channel with the one reported by `verify_recovery`.

## Apply this pattern to other workflows

The same pattern of **query, evaluate, approve, act, and verify** can support other workflows. A different incident type would use its own diagnostic tools, actions, approval rules, and verification criteria. The included tools and rules cover a Wi-Fi channel change.

## Where to look in the code

- [prompts.py](./src/prompts.py) · Agent instructions, step-specific prompts, tool result interpretation, and progress updates.
- [server.py](./src/server.py) · Tool availability, interaction with the model, and approval checks.
- [network_api/client.py](./src/network_api/client.py) · HTTP requests for selected tools.
- [network_api/mock.py](./src/network_api/mock.py) · Synthetic measurements and simulated device state changes.
- [Run the example](./RUN.md) · Inspect tool calls, approval, and follow-up measurements.
