"""
Streamlit frontend (ChatGPT / Claude style) for the House Construction Chatbot.
Run with:  streamlit run app.py
"""

import os
from pathlib import Path
import streamlit as st
from groq import Groq

# ---------------------------------------------------------------
# Page configuration
# ---------------------------------------------------------------
st.set_page_config(
    page_title="Construction Assistant",
    page_icon="🏗️",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------
# Custom CSS for a clean ChatGPT / Claude-inspired look
# ---------------------------------------------------------------
st.markdown(
    """
    <style>
    /* Hide default Streamlit menu and footer */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Main container spacing */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 5rem;
        max-width: 780px;
    }

    /* Hero welcome section */
    .hero-container {
        text-align: center;
        padding: 2.5rem 1rem 1.5rem 1rem;
    }
    .hero-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        background: rgba(217, 119, 6, 0.12);
        color: #d97706;
        border: 1px solid rgba(217, 119, 6, 0.28);
        margin-bottom: 0.9rem;
    }
    .hero-title {
        font-size: 2rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        margin-bottom: 0.45rem;
    }
    .hero-subtitle {
        font-size: 0.98rem;
        opacity: 0.75;
        max-width: 540px;
        margin: 0 auto;
        line-height: 1.5;
    }

    /* Suggestion buttons */
    div.stButton > button {
        border-radius: 12px;
        border: 1px solid rgba(128, 128, 128, 0.25);
        padding: 0.65rem 0.9rem;
        text-align: left;
        font-size: 0.88rem;
        transition: all 0.15s ease;
        width: 100%;
    }
    div.stButton > button:hover {
        border-color: #d97706;
        color: #d97706;
        transform: translateY(-1px);
    }

    /* Chat message styling */
    [data-testid="stChatMessage"] {
        border-radius: 14px;
        padding: 0.85rem 1rem;
        margin-bottom: 0.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------
# Configuration & Helpers
# ---------------------------------------------------------------
COMPANY_INFO_PATH = Path(__file__).parent / "company_info.txt"
AVAILABLE_MODELS = [
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b",
]


def get_api_key() -> str | None:
    """Read GROQ_API_KEY from Streamlit secrets, environment, or session state."""
    try:
        if "GROQ_API_KEY" in st.secrets:
            return st.secrets["GROQ_API_KEY"]
    except Exception:
        pass
    return os.environ.get("GROQ_API_KEY") or st.session_state.get("groq_api_key")


def load_company_info() -> str:
    if COMPANY_INFO_PATH.exists():
        return COMPANY_INFO_PATH.read_text(encoding="utf-8")
    return "No company_info.txt found."


def build_system_prompt(company_info: str) -> str:
    return f"""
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
5. Keep answers short, polite and easy to understand. Use clean formatting
   (bullet points or short paragraphs) when helpful.
6. If you need more details to help (city, plot size, budget), ask one
   short question.

COMPANY INFORMATION:
{company_info}
""".strip()


def stream_groq_reply(client: Groq, model: str, api_messages: list[dict]):
    stream = client.chat.completions.create(
        model=model,
        messages=api_messages,
        temperature=0.3,
        stream=True,
    )
    for chunk in stream:
        delta = chunk.choices[0].delta.content
        if delta:
            yield delta


# ---------------------------------------------------------------
# Session State Initialization
# ---------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

# ---------------------------------------------------------------
# Sidebar (ChatGPT / Claude style)
# ---------------------------------------------------------------
with st.sidebar:
    st.markdown("## 🏗️ Construction Bot")
    st.caption("Pakistani House Construction Assistant")

    if st.button("＋ New Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pending_prompt = None
        st.rerun()

    st.divider()

    selected_model = st.selectbox(
        "Model",
        AVAILABLE_MODELS,
        index=0,
        help="Switch the Groq AI model used for replies.",
    )

    if not get_api_key():
        entered_key = st.text_input(
            "Groq API Key",
            type="password",
            placeholder="gsk_...",
            help="Add GROQ_API_KEY in Streamlit Cloud Secrets or paste it here.",
        )
        if entered_key:
            st.session_state.groq_api_key = entered_key
            st.rerun()

    company_info = load_company_info()
    unfilled_count = company_info.count("[FILL IN]")

    st.markdown("#### Knowledge Base")
    if unfilled_count > 0:
        st.warning(
            f"`company_info.txt` mein abhi **{unfilled_count}** `[FILL IN]` fields baqi hain.",
            icon="⚠️",
        )
    else:
        st.success("`company_info.txt` completely filled!", icon="✅")

    with st.expander("View / Edit Company Info"):
        edited_info = st.text_area(
            "company_info.txt",
            value=company_info,
            height=240,
            label_visibility="collapsed",
        )
        if st.button("Save Company Info", use_container_width=True):
            COMPANY_INFO_PATH.write_text(edited_info, encoding="utf-8")
            st.success("Saved! Bot will use updated info.")
            st.rerun()

    st.divider()
    st.caption("Supports **English**, **Urdu**, and **Roman Urdu**.")

# ---------------------------------------------------------------
# Main Chat Area
# ---------------------------------------------------------------
if not st.session_state.messages and not st.session_state.pending_prompt:
    st.markdown(
        """
        <div class="hero-container">
            <div class="hero-badge">AI House Construction Assistant</div>
            <div class="hero-title">Assalam-o-Alaikum! Kaise madad karun?</div>
            <div class="hero-subtitle">
                Ask about construction services, grey structure vs. turnkey pricing,
                timelines, or our building process in English, Urdu, or Roman Urdu.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    starter_prompts = [
        "What construction services do you offer?",
        "Aap kin cities mein ghar banate hain?",
        "5 Marla house construction cost kya hogi?",
        "How does your house building process work?",
    ]

    col1, col2 = st.columns(2)
    for idx, prompt_text in enumerate(starter_prompts):
        target_col = col1 if idx % 2 == 0 else col2
        with target_col:
            if st.button(f"💬 {prompt_text}", key=f"starter_{idx}", use_container_width=True):
                st.session_state.pending_prompt = prompt_text
                st.rerun()

# Render existing conversation history
for msg in st.session_state.messages:
    avatar = "👤" if msg["role"] == "user" else "🏗️"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# Handle input from chat box or starter button
user_input = st.chat_input(
    "Ask anything about house construction (English, Urdu, Roman Urdu)..."
)
prompt = user_input or st.session_state.pending_prompt
st.session_state.pending_prompt = None

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    system_prompt = build_system_prompt(company_info)
    api_messages = [{"role": "system", "content": system_prompt}] + st.session_state.messages

    with st.chat_message("assistant", avatar="🏗️"):
        api_key = get_api_key()
        if not api_key:
            st.error(
                "GROQ_API_KEY missing hai. Streamlit Cloud Secrets mein `GROQ_API_KEY` add karein ya sidebar mein key enter karein."
            )
        else:
            try:
                client = Groq(api_key=api_key, timeout=30.0)
                reply_text = st.write_stream(
                    stream_groq_reply(client, selected_model, api_messages)
                )
                st.session_state.messages.append(
                    {"role": "assistant", "content": reply_text}
                )
            except Exception as error:
                st.error(f"Sorry, something went wrong: {error}")
