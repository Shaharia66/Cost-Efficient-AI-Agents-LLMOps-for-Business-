import os  # reads environment settings
from dotenv import load_dotenv  # loads the .env file
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings  # Gemini chat and embedding models
from langchain_core.vectorstores import InMemoryVectorStore  # simple document store for learning
from langchain_core.tools import tool  # turns a function into an agent tool
from langchain_core.messages import SystemMessage  # holds the agent's instructions
from langgraph.graph import StateGraph, MessagesState, START  # graph builder, message state, entry point
from langgraph.prebuilt import ToolNode, tools_condition  # runs tools and decides whether one is needed

load_dotenv()  # loads the key before any model is created

DOCS = [  # sample company documents
    "Refunds are allowed within 7 days of delivery.",  # refund policy
    "Standard delivery takes 3 to 5 working days.",  # delivery policy
    "Support is open Saturday to Thursday, 9 AM to 6 PM.",  # support hours
]  # ends the document list
store = InMemoryVectorStore(GoogleGenerativeAIEmbeddings(model="gemini-embedding-2"))  # Gemini turns text into vectors
store.add_texts(DOCS)  # converts documents to vectors and saves them

@tool  # makes this function callable by the model
def search_docs(query: str) -> str:  # RAG search tool
    """Search company policies about refunds, delivery and support."""  # tells the model when to use it
    results = store.similarity_search(query, k=2)  # fetches only 2 matches to limit tokens
    return "\n".join(d.page_content for d in results)  # joins the matches into text

@tool  # second tool
def order_status(order_id: str) -> str:  # looks up an order
    """Get the status of an order by its ID."""  # tool description for the model
    orders = {"A100": "Shipped", "A101": "Processing"}  # sample data instead of a database
    return orders.get(order_id.upper(), "Order not found")  # handles lowercase and unknown IDs

tools = [search_docs, order_status]  # all tools the agent can use
llm = ChatGoogleGenerativeAI(model=os.getenv("MODEL")).bind_tools(tools)  # Gemini model that knows the tools
POLICY = open("company_policy.txt", encoding="utf-8").read()  # loads the long fixed text once
SYSTEM = SystemMessage("You are a support agent. Use tools for facts. Answer briefly.\n\n" + POLICY)  # fixed text goes first, so it can be cached
def call_model(state: MessagesState):  # the model node
    reply = llm.invoke([SYSTEM] + state["messages"])  # sends instructions and conversation
    return {"messages": [reply]}  # adds the reply to the state

builder = StateGraph(MessagesState)  # starts the graph
builder.add_node("model", call_model)  # adds the model step
builder.add_node("tools", ToolNode(tools))  # adds the tool step
builder.add_edge(START, "model")  # begins with the model
builder.add_conditional_edges("model", tools_condition)  # goes to tools or ends
builder.add_edge("tools", "model")  # returns tool results to the model
agent = builder.compile()  # creates the runnable agent

def ask(question: str) -> dict:  # one function for terminal and API
    result = agent.invoke({"messages": [("user", question)]})  # runs the agent
    used = [m.usage_metadata for m in result["messages"] if getattr(m, "usage_metadata", None)]  # usage of every model call
    inp = sum(u["input_tokens"] for u in used)  # total input tokens, cached ones included
    out = sum(u["output_tokens"] for u in used)  # total output tokens
    cached = sum((u.get("input_token_details") or {}).get("cache_read", 0) for u in used)  # input tokens served from the cache
    cost = ((inp - cached) * float(os.getenv("INPUT_PRICE")) + cached * float(os.getenv("CACHED_PRICE")) + out * float(os.getenv("OUTPUT_PRICE"))) / 1_000_000  # cached tokens cost less
    return {"reply": result["messages"][-1].text, "calls": len(used), "input_tokens": inp, "cached_tokens": cached, "output_tokens": out, "cost_usd": round(cost, 6)}  # answer with measurements

if __name__ == "__main__":  # runs only from the terminal, not on import
    while True:  # keeps asking
        q = input("You (or 'exit'): ")  # reads a question
        if q == "exit":  # checks for quit
            break  # stops the loop
        print(ask(q))  # shows answer and cost