lines = []  # collects the policy lines
for i in range(1, 101):  # creates 100 numbered policy rules
    lines.append(  # adds one rule
        f"Policy {i}: For case type {i}, verify the customer's identity, record the request "  # first part of the rule
        f"in the support system and reply within {i % 5 + 1} working days. Escalate to a senior "  # second part, number varies
        "agent if the customer disputes the result twice. Keep a written note of every step."  # third part
    )  # ends the rule
open("company_policy.txt", "w", encoding="utf-8").write("\n".join(lines))  # saves the text file
print("Created company_policy.txt")  # confirms it worked