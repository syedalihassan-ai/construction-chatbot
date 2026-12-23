# Construction Company Chatbot

A small Python chatbot that answers client questions using Google Gemini.

## Files
- chatbot.py: the program (about 60 lines of code)
- company_info.txt: what the bot knows about your company. Edit this first.

## Setup (one time)

1. Install Python 3.9 or newer from python.org.
2. Install the Gemini library:

       pip install google-genai

3. Save your API key in your computer's settings (do NOT paste it into chatbot.py).

   Windows (PowerShell):

       $env:GEMINI_API_KEY="paste-your-key-here"

   Mac / Linux:

       export GEMINI_API_KEY="paste-your-key-here"

   This lasts for the current terminal window only. To make it permanent on
   Windows, run `setx GEMINI_API_KEY "paste-your-key-here"` and open a new window.

4. Open company_info.txt and replace every [FILL IN] with your real details.

## Run

    python chatbot.py

Type a question and press Enter. Type `exit` to stop.

## How it works
1. chatbot.py reads your key and company_info.txt.
2. It gives Gemini strict rules: answer only from the company information,
   and say "I don't have that information" otherwise.
3. Gemini's chat object remembers the conversation, so follow-up questions work.

## Keep your key safe
Never share it in chats, screenshots or public code (for example GitHub).
If it was exposed, delete it in Google AI Studio and create a new one.
