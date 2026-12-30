import sys

from dotenv import load_dotenv
from google.genai import types

from app.actions import confirmation_question, prepare_card_request
from app.faults import check_fault
from app.model import MODEL, make_client
from app.money import parse_try, present
from app.tool_schemas import TOOLS
from app.tools import create_payment_plan, get_balance, get_transactions

MAX_STEPS = 5
STEP_LIMIT_MESSAGE = "İsteğinizi tamamlayamadım. Lütfen daha basit bir şekilde sorun."
SERVICE_DOWN_MESSAGE = "Şu an bu bilgiye erişemiyorum. Lütfen daha sonra tekrar deneyin."

SYSTEM_PROMPT = (
    "You are a banking assistant. Always answer in Turkish. "
    "Amounts in tool results are already formatted. Copy them exactly. "
    "Use only tool results for account data. Never invent numbers. "
    "Before creating a payment plan, the user must state the number of months "
    "and which amount to split. "
    "If either is missing, do not create a plan: ask the user. "
    "A payment plan is only a preview. Nothing is applied or saved, "
    "so never say that it was."
)


def run_tool(name, args, customer_id):
    args = dict(args or {})
    args.pop("customer_id", None)
    try:
        check_fault(name)
        if name == "get_balance":
            return get_balance(customer_id, **args)
        if name == "get_transactions":
            return get_transactions(customer_id, **args)
        if name == "create_payment_plan":
            amount_minor = parse_try(args.pop("amount"))
            if amount_minor is None:
                return {"ok": False, "error": "INVALID_AMOUNT"}
            return create_payment_plan(amount_minor, **args)
        if name == "request_card":
            return prepare_card_request(customer_id, **args)
    except (TypeError, KeyError):
        return {"ok": False, "error": "INVALID_ARGUMENTS"}
    except (ConnectionError, TimeoutError):
        return {"ok": False, "error": "SERVICE_UNAVAILABLE"}
    return {"ok": False, "error": "UNKNOWN_TOOL"}


def answer(client, message, customer_id, trace=None, history=None, pending=None):
    config = types.GenerateContentConfig(
        tools=[TOOLS], system_instruction=SYSTEM_PROMPT
    )
    if history is None:
        history = []
    turn = history + [types.Content(role="user", parts=[types.Part(text=message)])]

    for step in range(MAX_STEPS):
        response = client.models.generate_content(
            model=MODEL, contents=turn, config=config
        )
        if not response.function_calls:
            turn.append(response.candidates[0].content)
            history[:] = turn
            return response.text
        if step == MAX_STEPS - 1:
            break

        results = []
        card_type = None
        outage = False
        for call in response.function_calls:
            result = run_tool(call.name, call.args, customer_id)
            if trace is not None:
                trace.append({"name": call.name, "args": dict(call.args or {})})
            print("TOOL:", call.name, call.args, "->", result)
            reply = types.FunctionResponse(
                id=call.id, name=call.name, response=present(result)
            )
            results.append(types.Part(function_response=reply))
            if result.get("needs_confirmation"):
                card_type = result["card_type"]
            if result.get("error") == "SERVICE_UNAVAILABLE":
                outage = True

        turn.append(response.candidates[0].content)
        turn.append(types.Content(role="user", parts=results))

        if outage:
            turn.append(
                types.Content(role="model", parts=[types.Part(text=SERVICE_DOWN_MESSAGE)])
            )
            history[:] = turn
            return SERVICE_DOWN_MESSAGE

        if card_type:
            question = confirmation_question(card_type)
            turn.append(types.Content(role="model", parts=[types.Part(text=question)]))
            history[:] = turn
            if pending is not None:
                pending["card_type"] = card_type
            return question

    return STEP_LIMIT_MESSAGE


if __name__ == "__main__":
    load_dotenv()
    customer_id = sys.argv[1]
    message = sys.argv[2]
    print(answer(make_client(), message, customer_id))