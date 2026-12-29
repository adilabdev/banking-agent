from dotenv import load_dotenv
from google import genai
from google.genai import types

MODEL = "gemini-3.5-flash-lite"
def make_client(delay=2.0, base_url=None, api_key=None):
    retry = types.HttpRetryOptions(
        attempts=4, initial_delay=delay, max_delay=20, jitter=delay / 2
    )
    http_options = types.HttpOptions(retry_options=retry, base_url=base_url)
    return genai.Client(api_key=api_key, http_options=http_options)


def ask(prompt):
    load_dotenv()
    client = make.client()
    response = client.models.generate_content(model=MODEL, contents=prompt)
    return response.text


if __name__ == "__main__":
    print(ask("Merhaba! Tek cümleyle kendini tanıt."))