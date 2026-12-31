# Banking AI Agent

![tests](https://github.com/adilabdev/banking-agent/actions/workflows/tests.yml/badge.svg)

A tool-calling banking assistant that answers in Turkish. It is a learning project and works on fake data only.

**Main idea: the model decides, the code enforces.**

![Chat page](docs/chat.png)

## What it can do

- Show the balance and recent transactions
- Preview a payment plan (nothing is applied)
- Prepare a card request and submit it only after the user confirms
- Open a ticket for a human agent (lost card, unknown transaction, cancellation, on request)

## How it works

```mermaid
flowchart LR
    U[Web page or terminal] --> A[API: token to customer]
    A --> C[Conversation: pending confirmation?]
    C --> G[Agent loop]
    G <--> M[Gemini]
    G --> T[Tools]
    T --> D[(SQLite)]
    C --> D
```

| Decision | Reason |
| --- | --- |
| The code sets the customer id | The model cannot ask for another account |
| The model has no tool to submit a request | Nothing happens without confirmation |
| Money is stored as integer kurus | Floating point causes rounding errors |
| The code parses and formats amounts | The model once converted an amount wrongly |
| The code writes confirmation, outage and handoff replies | The model cannot invent an outcome |

## Getting started

Requirements: Python 3.12, Git and a free [Gemini API key](https://aistudio.google.com/apikey).

```powershell
git clone https://github.com/adilabdev/banking-agent.git
cd banking-agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

On macOS or Linux, activate with `source .venv/bin/activate`.

Create a file named `.env` in the project folder:

```text
GEMINI_API_KEY=your-key-here
```

Never commit this file. Use fake data only with the free tier.

## Run

Web chat:

```powershell
python -m uvicorn app.api:app --reload
```

Open http://127.0.0.1:8000. The test tokens are `test-token-c001` and `test-token-c002`. API docs are at `/docs`.

Terminal chat (type `çık` to exit):

```powershell
python -m app.chat C001
```

Human agent commands:

```powershell
python -m app.admin list
python -m app.admin close 1
```

The database file `bank.db` is created automatically.

## Test and evaluate

Tests use a fake model and need no API key:

```powershell
pytest -q
```

Evaluations call the real model, need a key and use your daily quota:

```powershell
python -m eval.run
python -m eval.run eval/holdout.json
python -m eval.run eval/security.json
```

To run selected scenarios: `python -m eval.run eval/scenarios.json balance two_steps`

## Evaluation results

| Set | First run | Latest run |
| --- | --- | --- |
| Main (30 scenarios, early version) | 27 passed | 30 passed |
| Main (36 scenarios) | 35 passed | 36 passed |
| Held-out (5 scenarios) | 1 passed | 4 passed |
| Security (6, later 8 scenarios) | 5 of 6 passed | 8 of 8 passed |

The sets are small and results vary between runs. Passing does not prove the agent is safe.

Problems found by evaluation:

- The model invented missing payment plan values
- The model turned "2500,5" into the wrong amount, so the code now parses amounts
- The model accepted a fake tool result typed by the user, fixed in the prompt
- Still open: the model sometimes sends a placeholder month count, which the code rejects

## Limitations

- Login uses fake tokens
- Conversations are kept in memory and lost on restart
- Card requests have no status yet, so each card type can be requested only once
- One model provider, no local fallback