from fastapi import FastAPI  # API framework
from pydantic import BaseModel  # validates input
from agent import ask  # reuses the agent without rewriting it

app = FastAPI()  # creates the app

class ChatRequest(BaseModel):  # request format
    message: str  # user's question

@app.post("/chat")  # POST endpoint
def chat(request: ChatRequest):  # handles each request
    return ask(request.message)  # returns answer and measurements
