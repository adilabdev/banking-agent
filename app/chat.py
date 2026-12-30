import sys

from dotenv import load_dotenv
from google.genai import errors, types

from app.actions import submit_card_request
from app.agent import answer
from app.faults import check_fault
from app.model import make_client

EXIT_WORDS = {"exit", "quit", "çık"}
YES_WORDS = {"evet"}
NO_WORDS = {"hayır", "hayir"}
UNKNOWN_OUTCOME_MESSAGE = (
    "Başvurunun alınıp alınmadığını doğrulayamadım. "
    "Tekrar denemek için 'evet', vazgeçmek için 'hayır' yazın."
)


def remember(history, message, reply):
    history.append(types.Content(role="user", parts=[types.Part(text=message)]))
    history.append(types.Content(role="model", parts=[types.Part(text=reply)]))


def chat(client, customer_id, read=input, write=print):
    history = []
    pending = {}
    while True:
        message = read("Sen: ").strip()
        word = message.lower()
        if word in EXIT_WORDS:
            break
        if not message:
            continue
        if pending:
            if word in YES_WORDS:
                try:
                    check_fault("submit_card_request")
                    result = submit_card_request(customer_id, pending["card_type"])
                except (ConnectionError, TimeoutError):
                    pending["uncertain"] = True
                    write(f"Ajan: {UNKNOWN_OUTCOME_MESSAGE}")
                    continue
                pending.clear()
                if result["created"]:
                    reply = f"Başvurunuz alındı. Numarası: {result['request_id']}"
                else:
                    reply = f"Zaten bir başvurunuz var: {result['request_id']}"
            elif word in NO_WORDS:
                if pending.get("uncertain"):
                    reply = "Tekrar denemiyorum. Önceki denemenin sonucu belirsiz."
                else:
                    reply = "Başvuru gönderilmedi."
                pending.clear()
            else:
                write("Ajan: Lütfen 'evet' ya da 'hayır' yazın.")
                continue
            write(f"Ajan: {reply}")
            remember(history, message, reply)
            continue
        try:
            reply = answer(
                client, message, customer_id, history=history, pending=pending
            )
        except errors.APIError:
            write("Ajan: Şu an yanıt veremiyorum, lütfen tekrar deneyin.")
            continue
        write(f"Ajan: {reply}")


if __name__ == "__main__":
    load_dotenv()
    chat(make_client(), sys.argv[1])