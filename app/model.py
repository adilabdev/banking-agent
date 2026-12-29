from dotenv import load_dotenv
from google import genai

MODEL = "gemini-3.5-flash-lite"


def ask(prompt):
    load_dotenv()
    client = genai.Client()
    response = client.models.generate_content(model=MODEL, contents=prompt)
    return response.text


if __name__ == "__main__":
    print(ask("Merhaba! Tek cümleyle kendini tanıt."))