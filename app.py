import time
import requests
import streamlit as st

st.set_page_config(
    page_title="Deeksha Shetty | DeekshaGPT Resume Assistant",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Custom CSS for Executive Recruiter Look ---
st.markdown(
    """
    <style>
    /* Clean background and container spacing */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 920px;
    }
    /* Hero Banner */
    .hero-card {
        background: linear-gradient(135deg, #0F172A 0%, #1E3A5F 60%, #0F766E 100%);
        color: white;
        padding: 1.75rem 2rem;
        border-radius: 16px;
        margin-bottom: 1.25rem;
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.12);
    }
    .hero-title {
        font-size: 1.85rem;
        font-weight: 700;
        margin: 0 0 0.35rem 0;
        letter-spacing: -0.02em;
    }
    .hero-sub {
        font-size: 1rem;
        color: #CBD5E1;
        margin: 0 0 1rem 0;
    }
    .badge-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
    }
    .badge {
        background: rgba(255, 255, 255, 0.14);
        border: 1px solid rgba(255, 255, 255, 0.25);
        color: #F8FAFC;
        padding: 0.25rem 0.75rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 500;
    }
    /* Quick-action prompt buttons */
    div.stButton > button {
        border-radius: 10px;
        border: 1px solid #CBD5E1;
        background-color: #FFFFFF;
        color: #0F172A;
        font-weight: 500;
        padding: 0.55rem 0.85rem;
        transition: all 0.15s ease;
    }
    div.stButton > button:hover {
        border-color: #0F766E;
        color: #0F766E;
        background-color: #F0FDFA;
    }
    /* Hide default Streamlit footer/menu clutter */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Load Databricks Credentials ---
HOST = st.secrets["DATABRICKS_HOST"].strip().rstrip("/")
SPACE_ID = st.secrets["GENIE_SPACE_ID"].strip()
TOKEN = st.secrets["DATABRICKS_TOKEN"].strip()
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json",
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

    return "Genie is waking up the SQL warehouse—please send your question again in a few seconds.", conv_id


# --- Sidebar: Recruiter Snapshot & Contact ---
with st.sidebar:
    st.markdown("### 👩‍💻 Deeksha Shetty")
    st.caption("Supply Chain & Business Intelligence Data Analyst")
    st.divider()

    st.markdown("**📍 Location & Visa**")
    st.markdown(
        "- **Base:** Khalifa City, Abu Dhabi, UAE\n"
        "- **Visa:** UAE Resident (Family Visa)\n"
        "- **Availability:** Immediate / No Sponsorship Needed"
    )

    st.markdown("**🛠️ Core Stack**")
    st.markdown(
        "- **BI & Viz:** Power BI (DAX, Power Query), Excel\n"
        "- **Data & AI:** Databricks, SQL, Genie AI, Python\n"
        "- **Domain:** Supply Chain, ERP, KPI Reporting"
    )

    st.divider()
    st.markdown("**📬 Connect**")
    st.markdown("🔗 [LinkedIn Profile](https://www.linkedin.com/in/deekshashivaramshetty)")
    st.markdown("✉️ [deekshashivaramshetty@gmail.com](mailto:deekshashivaramshetty@gmail.com)")

    st.divider()
    if st.button("🔄 Reset Conversation", use_container_width=True):
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "Conversation reset! Ask me anything about Deeksha's experience, technical projects, or availability in Abu Dhabi.",
            }
        ]
        st.session_state.conversation_id = None
        st.rerun()

# --- Main Hero Header ---
st.markdown(
    """
    <div class="hero-card">
        <div class="hero-title">💬 DeekshaGPT — Interactive AI Resume</div>
        <div class="hero-sub">
            Powered by Databricks Genie & Unity Catalog • Query Deeksha Shetty's experience in natural language
        </div>
        <div class="badge-row">
            <span class="badge">🇦🇪 Abu Dhabi • UAE Family Visa</span>
            <span class="badge">🏢 Ex-Nestlé & Accenture (Germany)</span>
            <span class="badge">📊 Power BI • SQL • Databricks AI</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- Session State ---
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Welcome! I'm **DeekshaGPT**, connected live to Deeksha's resume database in Databricks. "
                "Click a starter question below or ask me anything about her supply chain analytics impact, "
                "Power BI & Databricks projects, or UAE visa status."
            ),
        }
    ]
if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = None

# --- Starter Question Grid (2x2) ---
st.markdown("**Suggested questions for hiring managers:**")
row1 = st.columns(2)
row2 = st.columns(2)
sample_questions = [
    ("🏢 Nestlé & Accenture impact", "Summarize Deeksha's experience and achievements at Nestlé and Accenture"),
    ("🇦🇪 UAE visa & availability", "What is Deeksha's UAE visa status, location, and availability?"),
    ("📊 Power BI & SQL projects", "What Power BI, SQL, and supply chain reporting projects has Deeksha built?"),
    ("🤖 Databricks & AI skills", "Tell me about Deeksha's Databricks, Unity Catalog, and AI skills"),
]

selected_sample = None
for col, (label, full_q) in zip(row1 + row2, sample_questions):
    if col.button(label, use_container_width=True):
        selected_sample = full_q

st.divider()

# --- Chat History with Custom Avatars ---
for message in st.session_state.messages:
    avatar = "👩‍💻" if message["role"] == "assistant" else "👔"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

# --- User Input ---
prompt = st.chat_input("Ask about Deeksha's experience, tools, or availability...") or selected_sample

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👔"):
        st.markdown(prompt)

    with st.chat_message("assistant", avatar="👩‍💻"):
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
