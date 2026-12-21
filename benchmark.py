import time  # measures response time
from agent import ask  # reuses your agent

QUESTIONS = [  # same questions for every step
    "Hello",  # no tool needed
    "What is your refund policy?",  # document search
    "Where is order A100?",  # order tool
    "How long does delivery take?",  # document search
    "Can I get a refund for order A101?",  # may use both tools
]  # ends the list

inp = out = cost = seconds = 0  # starts all totals at zero
for q in QUESTIONS:  # runs one question at a time
    start = time.perf_counter()  # starts the timer
    r = ask(q)  # calls the agent
    seconds += time.perf_counter() - start  # adds the time taken
    inp += r["input_tokens"]  # adds input tokens
    out += r["output_tokens"]  # adds output tokens
    cost += r["cost_usd"]  # adds estimated cost
    print(q, "->", r["reply"])  # shows the answer so you can check it

print("Input tokens:", inp)  # total for the table
print("Output tokens:", out)  # total for the table
print("Cost (USD):", round(cost, 6))  # total for the table
print("Average response time (s):", round(seconds / len(QUESTIONS), 2))  # average per question

