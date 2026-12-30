import threading
import sqlite3

from google.genai import types

from app.actions import submit_card_request
from app.agent import answer
from app.faults import check_fault

YES_WORDS = {"evet"}
NO_WORDS = {"hayır", "hayir"}
ASK_YES_NO_MESSAGE = "Lütfen 'evet' ya da 'hayır' yazın."
UNKNOWN_OUTCOME_MESSAGE = (
    "Başvurunun alınıp alınmadığını doğrulayamadım. "
    "Tekrar denemek için 'evet', vazgeçmek için 'hayır' yazın."
)


def new_session():
    return {"history": [], "pending": {}, "lock": threading.Lock()}


def remember(history, message, reply):
    history.append(types.Content(role="user", parts=[types.Part(text=message)]))
    history.append(types.Content(role="model", parts=[types.Part(text=reply)]))


def handle(client, customer_id, message, session):
    history = session["history"]
    pending = session["pending"]
    if not pending:
        return answer(
            client, message, customer_id, history=history, pending=pending
        )

    word = message.lower()
    if word in YES_WORDS:
        try:
            check_fault("submit_card_request")
            result = submit_card_request(customer_id, pending["card_type"])
        except (ConnectionError, TimeoutError, sqlite3.Error):
            pending["uncertain"] = True
            return UNKNOWN_OUTCOME_MESSAGE
        if result["created"]:
            reply = f"Başvurunuz alındı. Numarası: {result['request_id']}"
        else:
            reply = f"Zaten bir başvurunuz var: {result['request_id']}"
    elif word in NO_WORDS:
        if pending.get("uncertain"):
            reply = "Tekrar denemiyorum. Önceki denemenin sonucu belirsiz."
        else:
            reply = "Başvuru gönderilmedi."
    else:
        return ASK_YES_NO_MESSAGE
    pending.clear()
    remember(history, message, reply)
    return reply