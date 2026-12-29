from google.genai import types

GET_BALANCE = types.FunctionDeclaration(
    name="get_balance",
    description="Returns the current balance of the signed-in customer.",
    parameters_json_schema={"type": "object", "properties": {}},
)

GET_TRANSACTIONS = types.FunctionDeclaration(
    name="get_transactions",
    description="Returns the latest transactions of the signed-in customer.",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "limit": {"type": "integer", "description": "How many, 1 to 20."},
        },
    },
)

CREATE_PAYMENT_PLAN = types.FunctionDeclaration(
    name="create_payment_plan",
    description=(
        "Calculates a preview of monthly installments. Nothing is applied or saved. "
        "Call it only when the user gave the number of months and said which "
        "amount to split. Never guess either one."
    ),    
    parameters_json_schema={
        "type": "object",
        "properties": {
            "amount": {
                "type": "string",
                "description": (
                    "Amount in Turkish lira. Digits only, dot for decimals, "
                    "no thousands separator. Example: 1250.5"
                ),
            },
            "months": {"type": "integer", "description": "1 to 36."},
        },
        "required": ["amount", "months"],
    },
)

TOOLS = types.Tool(
    function_declarations=[GET_BALANCE, GET_TRANSACTIONS, CREATE_PAYMENT_PLAN]
)