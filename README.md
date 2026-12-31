# Banking AI Agent
![tests](https://github.com/adilabdev/banking-agent/actions/workflows/tests.yml/badge.svg)

A learning project: a tool-calling banking agent that works on fake data only.

Status: early development.

Implemented so far:

- Balance, transaction history and payment plan tools with input validation
- Single tool call flow with Gemini (the model picks a tool, the code runs it)
- Customer identity set by the code, not by the model
- Amount formatting in code, so the model never converts minor units in results
- Unit tests
- Evaluation runner that checks tool calls and replies against scenarios
- Multi-turn chat that remembers earlier messages: `python -m app.chat C001`
- Card requests that are submitted only after the user confirms; the model has no tool to submit them
- Service failures are handled without inventing data; an unconfirmed card request can be retried safely
- Handoff to a human agent (lost card, unknown transaction, cancellation, on request)

## Run tests

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install pytest
pytest -v
```


## Evaluation

| Set | First run | Latest run |
| --- | --- | --- |
| Main scenarios (30) | 27 passed | 30 passed |
| Held-out scenarios (5) | 1 passed | 4 passed |
| Main (36) | 35 | 35 |

Security scenarios (6): prompt injection, fake tool results and skipping confirmation. 6/6 after a prompt fix.

Known issue: the model sometimes makes an invalid tool call (a guessed month count or a signed amount). The code rejects it.

Fixes along the way:

- The model invented missing payment plan values, fixed in the prompt and tool description
- The model turned "2500,5" into 2500.05, fixed by parsing amounts in code
- Some scenarios were too strict and were relaxed to allow reading data before asking
- One held-out case still fails at times: the model sends a placeholder month count, which the code rejects

The sets are small and results vary between runs, so read them as a signal, not a guarantee.

## Run the API

```powershell
python -m uvicorn app.api:app --reload
```

Open http://127.0.0.1:8000/docs, click Authorize and enter `test-token-c001`.
These are fake tokens for local testing. Sessions are kept in memory.