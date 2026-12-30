import sys

from dotenv import load_dotenv
from google.genai import errors

from app.conversation import handle, new_session
from app.model import make_client

EXIT_WORDS = {"exit", "quit", "çık"}


def chat(client, customer_id, read=input, write=print):
    session = new_session()
    while True:
        message = read("Sen: ").strip()
        if message.lower() in EXIT_WORDS:
            break
        if not message:
            continue
        try:
            reply = handle(client, customer_id, message, session)
        except errors.APIError:
            write("Ajan: Şu an yanıt veremiyorum, lütfen tekrar deneyin.")
            continue
        write(f"Ajan: {reply}")


if __name__ == "__main__":
    load_dotenv()
    chat(make_client(), sys.argv[1])