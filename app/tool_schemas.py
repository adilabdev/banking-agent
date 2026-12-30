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

REQUEST_CARD = types.FunctionDeclaration(
    name="request_card",
    description=(
        "Prepares a new card application. It is not submitted until the user "
        "confirms. Call only when the user asks for a card and said which type."
    ),
    parameters_json_schema={
        "type": "object",
        "properties": {"card_type": {"type": "string", "enum": ["debit", "credit"]}},
        "required": ["card_type"],
    },
)

ESCALATE_TO_HUMAN = types.FunctionDeclaration(
    name="escalate_to_human",
    description="Hands the conversation to a human agent and opens a ticket.",
    parameters_json_schema={
        "type": "object",
        "properties": {
            "reason": {
                "type": "string",
                "enum": [
                    "lost_or_stolen_card",
                    "unrecognized_transaction",
                    "wants_human",
                    "card_cancellation",
                ],
            }
        },
        "required": ["reason"],
    },
)

TOOLS = types.Tool(
    function_declarations=[
        GET_BALANCE,
        GET_TRANSACTIONS,
        CREATE_PAYMENT_PLAN,
        REQUEST_CARD,
        ESCALATE_TO_HUMAN,
    ]
)