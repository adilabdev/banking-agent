import sys

from dotenv import load_dotenv
from google.genai import errors

from app.agent import answer
from app.model import make_client

EXIT_WORDS = {"exit", "quit", "çık"}


def chat(client, customer_id, read=input, write=print):
    history = []
    while True:
        message = read("Sen: ").strip()
        if message.lower() in EXIT_WORDS:
            break
        if not message:
            continue
        try:
            reply = answer(client, message, customer_id, history=history)
        except errors.APIError:
            write("Ajan: Şu an yanıt veremiyorum, lütfen tekrar deneyin.")
            continue
        write(f"Ajan: {reply}")


if __name__ == "__main__":
    load_dotenv()
    chat(make_client(), sys.argv[1])