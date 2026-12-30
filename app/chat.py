import sys

from dotenv import load_dotenv
from google.genai import errors, types

from app.actions import submit_card_request
from app.agent import answer
from app.model import make_client

EXIT_WORDS = {"exit", "quit", "çık"}
YES_WORDS = {"evet"}
NO_WORDS = {"hayır", "hayir"}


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
                result = submit_card_request(customer_id, pending.pop("card_type"))
                if result["created"]:
                    reply = f"Başvurunuz alındı. Numarası: {result['request_id']}"
                else:
                    reply = f"Zaten bir başvurunuz var: {result['request_id']}"
            elif word in NO_WORDS:
                pending.clear()
                reply = "Başvuru gönderilmedi."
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