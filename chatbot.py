"""
A simple customer-query chatbot for a house construction company.
Powered by Groq. Run it with:  python chatbot.py
"""

import os
from groq import Groq

# The Groq model to use.
MODEL = "qwen/qwen3.8-27b"

# ---------------------------------------------------------------
# Step 1: Read the Groq API key from your computer's settings.
# (Never type the key inside this file, so it can't leak.)
# ---------------------------------------------------------------
api_key = os.environ.get("GROQ_API_KEY")
if not api_key:
    raise SystemExit("GROQ_API_KEY is not set. Set it with: $env:GROQ_API_KEY='your-key'")

# ---------------------------------------------------------------
# Step 2: Load what the bot is allowed to know about your company.
# Edit company_info.txt to change its knowledge. No code changes needed.
# ---------------------------------------------------------------
with open("company_info.txt", encoding="utf-8") as f:
    company_info = f.read()

# ---------------------------------------------------------------
# Step 3: Give the bot its instructions (its "personality" and rules).
# ---------------------------------------------------------------
SYSTEM_PROMPT = f"""
You are the friendly customer assistant of a house construction company
that builds houses in different cities of Pakistan.

RULES:
1. Answer ONLY using the COMPANY INFORMATION below.
2. If the answer is not in the information, or the line still says
   [FILL IN], say clearly: "I'm sorry, I don't have that information."
   Then offer to connect the customer with our team using the contact
   details given. Never guess.
3. Never invent prices, delivery times, discounts or promises.
   If asked for a price, give only the ranges in the information and
   say that the final quote needs a site visit.
4. Reply in the same language the customer uses (English, Urdu or
   Roman Urdu).
5. Keep answers short, polite and easy to understand.
6. If you need more details to help (city, plot size, budget), ask one
   short question.

COMPANY INFORMATION:
{company_info}
"""

# ---------------------------------------------------------------
# Step 4: Start a chat. Keep conversation history in `messages`.
# ---------------------------------------------------------------
client = Groq(api_key=api_key, timeout=30.0)
messages = [
    {"role": "system", "content": SYSTEM_PROMPT},
]

# ---------------------------------------------------------------
# Step 5: The conversation loop.
# ---------------------------------------------------------------
print("Chatbot is ready. Type your question (or 'exit' to stop).\n")

while True:
    user_text = input("You: ").strip()

    if user_text.lower() in ("exit", "quit"):
        print("Bot: Thank you for contacting us. Goodbye!")
        break
    if not user_text:
        continue

    try:
        messages.append({"role": "user", "content": user_text})
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.3,  # low = more careful, less creative
        )
        reply_text = response.choices[0].message.content
        messages.append({"role": "assistant", "content": reply_text})
        print(f"Bot: {reply_text}\n")
    except Exception as error:
        messages.pop()  # remove failed user turn from history
        print("Bot: Sorry, something went wrong. Please try again.")
        print(f"(Technical detail: {error})\n")
