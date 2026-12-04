import time
import requests
import streamlit as st

st.set_page_config(
    page_title="DeekshaGPT | AI Resume Assistant",
    page_icon="💬",
    layout="centered"
)

# Load and clean Databricks credentials from Streamlit Secrets
HOST = st.secrets["DATABRICKS_HOST"].strip().rstrip("/")
SPACE_ID = st.secrets["GENIE_SPACE_ID"].strip()
TOKEN = st.secrets["DATABRICKS_TOKEN"].strip()
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

def ask_genie(question: str, conversation_id: str | None = None):
    """Sends a question to Databricks Genie Conversation API and polls until completed."""
    if conversation_id is None:
        url = f"{HOST}/api/2.0/genie/spaces/{SPACE_ID}/start-conversation"
    else:
        url = f"{HOST}/api/2.0/genie/spaces/{SPACE_ID}/conversations/{conversation_id}/messages"

    resp = requests.post(url, headers=HEADERS, json={"content": question}, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    conv_id = data.get("conversation_id") or data["conversation"]["id"]
    msg_id = data.get("message_id") or data["message"]["id"]

    # Poll until Genie finishes executing SQL and generating its response
    status_url = f"{HOST}/api/2.0/genie/spaces/{SPACE_ID}/conversations/{conv_id}/messages/{msg_id}"
    for _ in range(30):
        poll = requests.get(status_url, headers=HEADERS, timeout=30)
        poll.raise_for_status()
        msg_data = poll.json()
        status = msg_data.get("status")

        if status == "COMPLETED":
            reply_parts = []
            for att in msg_data.get("attachments", []):
                if "text" in att and "content" in att["text"]:
                    reply_parts.append(att["text"]["content"])
            final_text = (
                "\n\n".join(reply_parts)
                if reply_parts
                else msg_data.get("content", "No response returned.")
            )
            return final_text, conv_id

        if status in ("FAILED", "CANCELLED"):
            return "Sorry, Genie couldn't process that question right now. Please try rephrasing.", conv_id

        time.sleep(2)

    return "Genie is taking longer than expected (SQL warehouse may be waking up). Please try again in a few seconds.", conv_id


# --- UI Header ---
st.title("💬 DeekshaGPT")
st.caption(
    "Ask anything about Deeksha Shetty's experience at Nestlé & Accenture, "
    "Power BI & Databricks skills, or UAE visa status."
)

# Initialize chat session
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hi! I'm DeekshaGPT, powered by Databricks Genie. Ask me about "
                "Deeksha's supply chain analytics experience, technical skills, or "
                "availability in Abu Dhabi!"
            ),
        }
    ]
if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = None

# Quick starter question buttons for recruiters
st.markdown("**Quick questions for recruiters:**")
cols = st.columns(3)
sample_questions = [
    "Summarize Nestlé experience",
    "UAE visa & location?",
    "Power BI & AI skills?",
]
selected_sample = None
for col, q in zip(cols, sample_questions):
    if col.button(q, use_container_width=True):
        selected_sample = q

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Handle user input (either from button click or chat box)
prompt = st.chat_input("Ask a question about Deeksha's resume...") or selected_sample

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Querying Databricks Genie..."):
            try:
                answer, conv_id = ask_genie(prompt, st.session_state.conversation_id)
                st.session_state.conversation_id = conv_id
            except requests.exceptions.HTTPError as e:
                answer = f"HTTP {e.response.status_code}: {e.response.text}"
            except Exception as e:
                answer = f"Connection error: {e}"
            st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})
