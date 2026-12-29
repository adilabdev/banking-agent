import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.model import MODEL
from app.tool_schemas import TOOLS

load_dotenv()
client = genai.Client()
config = types.GenerateContentConfig(tools=[TOOLS])
response = client.models.generate_content(
    model=MODEL, contents=sys.argv[1], config=config
)

if response.function_calls:
    for call in response.function_calls:
        print("TOOL:", call.name, call.args)
else:
    print("TEXT:", response.text)