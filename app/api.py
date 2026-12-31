from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from google.genai import errors
from pydantic import BaseModel, ConfigDict, Field

from app.conversation import handle, new_session
from app.model import make_client

# Fake tokens for local testing only. Real login comes later.
TOKENS = {"test-token-c001": "C001", "test-token-c002": "C002"}

load_dotenv()
app = FastAPI(title="Banking Agent")
bearer = HTTPBearer(auto_error=False)
# One conversation per customer, kept in memory until the server stops.
SESSIONS = {}
PAGE = Path(__file__).with_name("static") / "index.html"

class ChatRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    message: str = Field(min_length=1, max_length=1000)


class ChatResponse(BaseModel):
    reply: str


@lru_cache
def get_client():
    return make_client()


def get_customer_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
):
    token = credentials.credentials if credentials else None
    if token not in TOKENS:
        raise HTTPException(status_code=401, detail="Invalid token")
    return TOKENS[token]

@app.get("/")
def page():
    return FileResponse(PAGE)

@app.post("/chat", response_model=ChatResponse)
def chat(
    body: ChatRequest,
    customer_id: str = Depends(get_customer_id),
    client=Depends(get_client),
):
    session = SESSIONS.setdefault(customer_id, new_session())
    try:
        with session["lock"]:
            reply = handle(client, customer_id, body.message, session)
    except errors.APIError:
        raise HTTPException(status_code=503, detail="Model service unavailable")
    return ChatResponse(reply=reply or "")