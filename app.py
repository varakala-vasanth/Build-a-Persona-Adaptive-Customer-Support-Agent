"""
app.py
Streamlit UI for the Persona-Adaptive Customer Support Agent.
Run with: streamlit run app.py
"""
import json
import logging
import sys
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO, stream=sys.stdout,
                    format="%(asctime)s [%(levelname)s] %(message)s")

# ── Page Config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Persona Support Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS Styling ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  /* ── Global ── */
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

  html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
  }

  .stApp {
    background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    min-height: 100vh;
  }

  /* ── Sidebar ── */
  [data-testid="stSidebar"] {
    background: rgba(15, 12, 41, 0.95) !important;
    border-right: 1px solid rgba(255,255,255,0.08);
  }

  [data-testid="stSidebar"] * {
    color: #e2e8f0 !important;
  }

  /* ── Persona Badge ── */
  .persona-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 14px;
    border-radius: 20px;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 0.3px;
    margin-bottom: 8px;
  }
  .badge-tech {
    background: rgba(59, 130, 246, 0.2);
    color: #93c5fd;
    border: 1px solid rgba(59, 130, 246, 0.4);
  }
  .badge-frustrated {
    background: rgba(239, 68, 68, 0.2);
    color: #fca5a5;
    border: 1px solid rgba(239, 68, 68, 0.4);
  }
  .badge-exec {
    background: rgba(168, 85, 247, 0.2);
    color: #d8b4fe;
    border: 1px solid rgba(168, 85, 247, 0.4);
  }

  /* ── Chat Bubbles ── */
  .user-bubble {
    background: linear-gradient(135deg, #3730a3, #6d28d9);
    border-radius: 18px 18px 4px 18px;
    padding: 14px 18px;
    margin: 8px 0;
    color: #f1f5f9;
    font-size: 15px;
    line-height: 1.6;
    box-shadow: 0 4px 20px rgba(109, 40, 217, 0.3);
    max-width: 80%;
    margin-left: auto;
  }

  .agent-bubble {
    background: rgba(30, 27, 75, 0.8);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 18px 18px 18px 4px;
    padding: 14px 18px;
    margin: 8px 0;
    color: #e2e8f0;
    font-size: 15px;
    line-height: 1.6;
    backdrop-filter: blur(10px);
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
    max-width: 85%;
  }

  .agent-bubble h1, .agent-bubble h2, .agent-bubble h3 {
    color: #a5b4fc !important;
    margin-top: 12px;
  }

  .agent-bubble code {
    background: rgba(99, 102, 241, 0.2);
    color: #c4b5fd;
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 13px;
  }

  .agent-bubble pre {
    background: rgba(10, 10, 30, 0.6);
    border: 1px solid rgba(99, 102, 241, 0.3);
    border-radius: 8px;
    padding: 12px;
    overflow-x: auto;
  }

  /* ── Meta Info Panel ── */
  .meta-panel {
    background: rgba(15, 12, 41, 0.6);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 10px;
    padding: 10px 14px;
    margin-top: 6px;
    font-size: 12px;
    color: #94a3b8;
    display: flex;
    gap: 16px;
    flex-wrap: wrap;
    align-items: center;
  }

  .meta-item {
    display: flex;
    align-items: center;
    gap: 5px;
  }

  /* ── Escalation Alert ── */
  .escalation-banner {
    background: linear-gradient(135deg, rgba(239,68,68,0.2), rgba(220,38,38,0.15));
    border: 1px solid rgba(239, 68, 68, 0.5);
    border-radius: 12px;
    padding: 16px 20px;
    margin: 10px 0;
    color: #fca5a5;
  }

  .escalation-banner h4 {
    color: #ef4444 !important;
    margin-bottom: 6px;
    font-size: 15px;
  }

  /* ── Header ── */
  .app-header {
    background: linear-gradient(135deg, rgba(99,102,241,0.15), rgba(168,85,247,0.1));
    border: 1px solid rgba(99,102,241,0.25);
    border-radius: 16px;
    padding: 24px 30px;
    margin-bottom: 24px;
    backdrop-filter: blur(10px);
  }

  .app-header h1 {
    font-size: 28px;
    font-weight: 700;
    background: linear-gradient(135deg, #a5b4fc, #c4b5fd, #f0abfc);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0 0 6px 0;
  }

  .app-header p {
    color: #94a3b8;
    margin: 0;
    font-size: 14px;
  }

  /* ── Stat Cards ── */
  .stat-card {
    background: rgba(30, 27, 75, 0.7);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 16px;
    text-align: center;
    margin-bottom: 10px;
  }
  .stat-value {
    font-size: 28px;
    font-weight: 700;
    color: #a5b4fc;
  }
  .stat-label {
    font-size: 12px;
    color: #64748b;
    margin-top: 4px;
  }

  /* ── Input Bar ── */
  .stTextInput > div > div > input {
    background: rgba(30, 27, 75, 0.8) !important;
    border: 1px solid rgba(99,102,241,0.4) !important;
    border-radius: 12px !important;
    color: #f1f5f9 !important;
    padding: 12px 16px !important;
  }

  .stButton > button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    transition: all 0.2s ease !important;
  }

  .stButton > button:hover {
    background: linear-gradient(135deg, #818cf8, #a78bfa) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 15px rgba(99,102,241,0.4) !important;
  }

  /* ── Divider ── */
  hr { border-color: rgba(255,255,255,0.08) !important; }

  /* ── Scrollbar ── */
  ::-webkit-scrollbar { width: 6px; }
  ::-webkit-scrollbar-track { background: transparent; }
  ::-webkit-scrollbar-thumb {
    background: rgba(99,102,241,0.4);
    border-radius: 3px;
  }
</style>
""", unsafe_allow_html=True)


# ── Session State Init ─────────────────────────────────────────────────────────
def init_session():
    defaults = {
        "messages": [],           # chat history [{role, content, persona, sources, score, escalated}]
        "pipeline": None,         # RAGPipeline instance
        "kb_stats": None,         # collection stats
        "total_queries": 0,
        "escalations": 0,
        "persona_counts": {"Technical Expert": 0, "Frustrated User": 0, "Business Executive": 0},
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_session()


# ── Pipeline Loader ────────────────────────────────────────────────────────────
@st.cache_resource(show_spinner=False)
def load_pipeline():
    from src.rag_pipeline import LocalRAGPipeline
    return LocalRAGPipeline()


# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🤖 Support Agent")
    st.markdown("*Persona-Adaptive AI*")
    st.markdown("---")

    # KB Status
    st.markdown("### 📚 Knowledge Base")
    if st.button("🔄 Load / Refresh KB", use_container_width=True):
        with st.spinner("Connecting to vector store..."):
            try:
                st.session_state.pipeline = load_pipeline()
                st.session_state.kb_stats = st.session_state.pipeline.get_collection_stats()
            except Exception as e:
                st.error(f"Failed to load pipeline: {e}")

    if st.session_state.kb_stats:
        stats = st.session_state.kb_stats
        st.success(f"✅ {stats['total_chunks']} chunks indexed")
        st.caption(f"Collection: `{stats['collection']}`")
    else:
        st.warning("⚠️ KB not loaded. Click above.")

    st.markdown("---")

    # Session Stats
    st.markdown("### 📊 Session Stats")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-value">{st.session_state.total_queries}</div>
            <div class="stat-label">Queries</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-value">{st.session_state.escalations}</div>
            <div class="stat-label">Escalated</div>
        </div>""", unsafe_allow_html=True)

    # Persona breakdown
    st.markdown("**Persona Breakdown**")
    pc = st.session_state.persona_counts
    total = sum(pc.values()) or 1
    for persona, emoji in [("Technical Expert", "🔧"), ("Frustrated User", "😤"), ("Business Executive", "💼")]:
        pct = int(pc[persona] / total * 100)
        st.markdown(f"{emoji} **{persona.split()[0]}**: {pc[persona]} ({pct}%)")

    st.markdown("---")

    # Settings
    st.markdown("### ⚙️ Settings")
    top_k = st.slider("Top-K Retrieval", min_value=1, max_value=5, value=3)
    conf_threshold = st.slider("Confidence Threshold", min_value=0.1, max_value=0.8,
                                value=0.40, step=0.05)

    st.markdown("---")
    if st.button("🗑️ Clear Conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.total_queries = 0
        st.session_state.escalations = 0
        st.session_state.persona_counts = {"Technical Expert": 0, "Frustrated User": 0, "Business Executive": 0}
        st.rerun()

    # Quick test buttons
    st.markdown("### 🧪 Quick Tests")
    test_queries = {
        "🔧 Technical": "What are the header parameter requirements for bearer token auth implementation?",
        "😤 Frustrated": "Where is the guide to clear cookies? It's been an hour and nothing loads!",
        "💼 Executive": "What is the business impact and resolution timeline for billing disputes?",
        "⚠️ Escalate": "I have duplicate charges on my billing and demand an immediate refund!",
    }
    for label, query in test_queries.items():
        if st.button(label, use_container_width=True, key=f"test_{label}"):
            st.session_state["prefill_query"] = query
            st.rerun()


# ── Main Header ────────────────────────────────────────────────────────────────
st.markdown("""
<div class="app-header">
  <h1>🤖 Persona-Adaptive Support Agent</h1>
  <p>AI-powered customer support that adapts its tone and detail level to every customer's communication style</p>
</div>
""", unsafe_allow_html=True)


# ── Helper: Render Persona Badge ───────────────────────────────────────────────
def render_persona_badge(persona: str, confidence: float) -> str:
    class_map = {
        "Technical Expert": ("badge-tech", "🔧"),
        "Frustrated User": ("badge-frustrated", "😤"),
        "Business Executive": ("badge-exec", "💼"),
    }
    css_class, emoji = class_map.get(persona, ("badge-tech", "🤖"))
    return (
        f'<span class="persona-badge {css_class}">'
        f'{emoji} {persona} &nbsp;·&nbsp; {int(confidence * 100)}% confidence'
        f'</span>'
    )


# ── Chat History ───────────────────────────────────────────────────────────────
chat_container = st.container()

with chat_container:
    if not st.session_state.messages:
        st.markdown("""
        <div style="text-align:center; padding: 60px 20px; color: #475569;">
            <div style="font-size: 48px; margin-bottom: 16px;">💬</div>
            <h3 style="color: #94a3b8; font-weight: 500;">Start the Conversation</h3>
            <p style="font-size: 14px;">Type your support question below, or use the Quick Tests in the sidebar.</p>
        </div>
        """, unsafe_allow_html=True)

    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.markdown(f'<div class="user-bubble">💬 {msg["content"]}</div>', unsafe_allow_html=True)

        else:
            # Persona badge
            if msg.get("persona"):
                badge = render_persona_badge(msg["persona"], msg.get("confidence", 0))
                st.markdown(badge, unsafe_allow_html=True)

            # Escalation banner
            if msg.get("escalated"):
                st.markdown(f"""
                <div class="escalation-banner">
                  <h4>🚨 Escalated to Human Agent</h4>
                  <p>{msg.get("escalation_reason", "")}</p>
                </div>""", unsafe_allow_html=True)

            # Agent bubble
            st.markdown(f'<div class="agent-bubble">{msg["content"]}</div>', unsafe_allow_html=True)

            # Meta panel
            sources_str = " · ".join(f"📄 {s}" for s in msg.get("sources", []))
            score = msg.get("score", 0)
            score_color = "#4ade80" if score >= 0.6 else "#fbbf24" if score >= 0.4 else "#f87171"
            st.markdown(f"""
            <div class="meta-panel">
              <div class="meta-item">🎯 <strong style="color:{score_color};">Score: {score:.2f}</strong></div>
              <div class="meta-item">{sources_str}</div>
            </div>""", unsafe_allow_html=True)

            # Handoff JSON expander
            if msg.get("handoff_summary"):
                with st.expander("📋 Human Handoff Summary (JSON)", expanded=False):
                    try:
                        parsed = json.loads(msg["handoff_summary"])
                        st.json(parsed)
                    except Exception:
                        st.code(msg["handoff_summary"], language="json")


# ── Input Form ─────────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)

with st.form(key="chat_form", clear_on_submit=True):
    prefill = st.session_state.pop("prefill_query", "")
    user_input = st.text_input(
        label="Your message",
        value=prefill,
        placeholder="Describe your issue or ask a question...",
        label_visibility="collapsed",
    )
    submitted = st.form_submit_button("Send ➤", use_container_width=False)


# ── Message Processing ─────────────────────────────────────────────────────────
if submitted and user_input.strip():
    # Ensure pipeline is loaded
    if st.session_state.pipeline is None:
        try:
            st.session_state.pipeline = load_pipeline()
            st.session_state.kb_stats = st.session_state.pipeline.get_collection_stats()
        except Exception as e:
            st.error(f"❌ Could not load pipeline: {e}\n\nMake sure GEMINI_API_KEY is set in .env")
            st.stop()

    query = user_input.strip()

    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": query})

    with st.spinner("🔍 Analyzing persona and retrieving context..."):
        try:
            from src.classifier import classify_customer_persona
            from src.rag_pipeline import LocalRAGPipeline
            from src.generator import generate_adaptive_response
            from src.config import CONFIDENCE_THRESHOLD

            # 1. Classify persona
            classification = classify_customer_persona(query)
            persona = classification["persona"]
            confidence = classification["confidence"]
            reasoning = classification["reasoning"]

            # 2. Retrieve context
            pipeline = st.session_state.pipeline
            context_chunks = pipeline.retrieve_context(query, top_k=top_k)

            # 3. Override threshold from sidebar
            import src.config as cfg
            cfg.CONFIDENCE_THRESHOLD = conf_threshold

            # 4. Generate response
            history_for_gen = [
                {"role": m["role"], "content": m["content"], "persona": m.get("persona")}
                for m in st.session_state.messages[-8:]
            ]
            result = generate_adaptive_response(
                user_query=query,
                persona=persona,
                context_chunks=context_chunks,
                conversation_history=history_for_gen,
            )

            # 5. Update stats
            st.session_state.total_queries += 1
            if persona in st.session_state.persona_counts:
                st.session_state.persona_counts[persona] += 1
            if result["escalated"]:
                st.session_state.escalations += 1

            # 6. Save agent message
            st.session_state.messages.append({
                "role": "assistant",
                "content": result["response"],
                "persona": persona,
                "confidence": confidence,
                "reasoning": reasoning,
                "sources": result.get("sources", []),
                "score": result.get("best_score", 0.0),
                "escalated": result["escalated"],
                "escalation_reason": result.get("escalation_reason"),
                "handoff_summary": result.get("handoff_summary"),
            })

        except Exception as e:
            st.error(f"❌ An error occurred: {e}")
            logging.exception("Error processing message")

    st.rerun()
