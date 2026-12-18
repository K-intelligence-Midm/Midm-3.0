# Hands-on Guides for Mi:dm K 3.0 Pro

Mi:dm K 3.0 Pro can help an application decide what to analyze, turn computed results into a report, or select tools and explain the outcome of an approved action. Each guide walks through a concrete task, the inputs the model receives, and what the application does with its response.

## API availability

**Mi:dm K 3.0 Pro is available via API through [KT Token Factory (Preview)](https://tokenfactory.kt.com/models/kt/midm-k-3.0-pro) and [OpenRouter](https://openrouter.ai/kt/midm-k-3.0-pro).** Both examples call `kt/midm-k-3.0-pro` through OpenRouter.

## Use cases

| Use case | What the model can do | Example |
|---|---|---|
| **Data analysis and reporting** | Select an additional metric to compare and charts to show, then write a summary and recommend a follow-up based on computed figures | [Sales Report](./tutorial/demo-1-sales-report/) |
| **Tool-using agent** | Select diagnostic tools, propose an action based on observations, and explain the outcome after an approved action | [Network Recovery Agent](./tutorial/demo-2-network-agent/) |

In both examples, the application defines the available choices, validates the model's selection, and carries out the work. For the sales report, that means computing metrics and rendering charts. For network recovery, it means issuing HTTP requests, enforcing approval, and collecting follow-up measurements.
