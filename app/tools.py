# Money is stored in minor units: 100 = 1 TRY
ACCOUNTS = {
    "C001": {"name": "Test Customer", "balance_minor": 1_250_000},
}


def get_balance(customer_id):
    account = ACCOUNTS.get(customer_id)
    if account is None:
        return {"ok": False, "error": "CUSTOMER_NOT_FOUND"}
    return {"ok": True, "balance_minor": account["balance_minor"]}