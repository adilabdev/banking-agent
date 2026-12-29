# Banking AI Agent

A learning project: a tool-calling banking agent that works on fake data only.

Status: early development.

Implemented so far:

- Balance, transaction history and payment plan tools with input validation
- Single tool call flow with Gemini (the model picks a tool, the code runs it)
- Customer identity set by the code, not by the model
- Amount formatting in code, so the model never converts minor units in results
- Unit tests
- Evaluation runner that checks tool calls and replies against scenarios

## Run tests

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install pytest
pytest -v
```


## Evaluation

| Set | Before the prompt fix | After |
| --- | --- | --- |
| Main scenarios (30) | 27 passed | 29 passed |
| Held-out scenarios (5) | 1 passed | 5 passed |

The remaining failure was an over-strict scenario, corrected afterwards.
The sets are small and each result comes from a single run, so read them as a signal, not a guarantee.