"""Commands for the human agent. The model has no access to these."""

import sys

from app.escalation import close_ticket, list_tickets


def main(args):
    if args == ["list"]:
        for ticket in list_tickets():
            print(
                f"T{ticket['id']:04d}",
                ticket["customer_id"],
                ticket["reason"],
                ticket["status"],
            )
    elif len(args) == 2 and args[0] == "close" and args[1].isdecimal():
        closed = close_ticket(int(args[1]))
        print("Closed." if closed else "No open ticket with that number.")
    else:
        print("Usage: python -m app.admin list | close <number>")


if __name__ == "__main__":
    main(sys.argv[1:])