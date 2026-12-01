"""
Company Policy Assistant  (PS 34 - GenAI LLM Mini Project)

A RAG chatbot that answers employee questions on leave, travel and
reimbursement from company policy PDFs stored in ChromaDB, and shows
which policy file (and page) every answer came from.

Run:  streamlit run app.py
"""
import re
import time

import streamlit as st

import rag_engine as rag

st.set_page_config(page_title="Company Policy Assistant", page_icon="🏢", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 2rem; max-width: 1100px;}
.src-badge {display:inline-block; background:#e8f0fe; color:#1a3d7c; border:1px solid #c3d4f7;
            border-radius:8px; padding:4px 10px; margin:4px 6px 0 0; font-size:0.88rem;}
.nf-badge  {display:inline-block; background:#fff4e5; color:#8a4b00; border:1px solid #ffd59e;
            border-radius:8px; padding:4px 10px; margin-top:4px; font-size:0.88rem;}
.small-note {color:#6b7280; font-size:0.8rem;}
</style>
""", unsafe_allow_html=True)

SAMPLE_QUESTIONS = [
    "How many casual leaves do I get in a year?",
    "What is the hotel limit for a Band B employee in Mumbai?",
    "What is the deadline to submit an expense claim?",
    "How many days can I work from home per week?",
]


# ---------------------------------------------------------------------------
# Session state + index
# ---------------------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending" not in st.session_state:
    st.session_state.pending = None

USER_AVATAR = ":material/person:"
BOT_AVATAR = ":material/support_agent:"


def ask_sample(q):
    st.session_state.pending = q

if not rag.indexed_files():
    with st.spinner("First run: reading policy PDFs and building the ChromaDB index ..."):
        rag.build_index(rebuild=True)

files = rag.indexed_files()

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header("📚 Policy documents")
    st.caption("Stored in ChromaDB with the file name as metadata")
    for name, n in files.items():
        st.markdown(f"📄 **{name}**  \n<span class='small-note'>{n} chunks</span>",
                    unsafe_allow_html=True)

    st.divider()
    scope = st.selectbox("🔎 Search in", ["All policies"] + list(files.keys()))
    model = st.selectbox("🧠 LLM (via Ollama)", ["llama3.2", "qwen2.5:3b"])

    st.divider()
    uploaded = st.file_uploader("➕ Add a policy PDF", type="pdf")
    if uploaded and st.button("Add to knowledge base", use_container_width=True):
        path = rag.POLICY_DIR / uploaded.name
        path.write_bytes(uploaded.getvalue())
        with st.spinner(f"Indexing {uploaded.name} ..."):
            n = rag.add_pdf(path)
        st.success(f"Added {uploaded.name} ({n} chunks)")
        time.sleep(1)
        st.rerun()

    c1, c2 = st.columns(2)
    if c1.button("🔄 Re-index", use_container_width=True, help="Rebuild the ChromaDB index from the policies folder"):
        with st.spinner("Rebuilding ..."):
            rag.build_index(rebuild=True)
        st.rerun()
    if c2.button("🗑️ Clear", use_container_width=True, help="Clear the chat history"):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.caption(f"Embeddings: {rag.EMBED_MODEL} · Top-k: {rag.TOP_K} · "
               f"Chunk: {rag.CHUNK_SIZE} chars")

# ---------------------------------------------------------------------------
# Main area
# ---------------------------------------------------------------------------
st.title("🏢 Company Policy Assistant")
st.write("Ask about **leave, travel, reimbursement or work-from-home** rules. "
         "Every answer comes only from the company policy PDFs and shows **which policy file** it came from.")


def render_sources(sources, retrieved):
    if sources:
        badges = "".join(f"<span class='src-badge'>📄 {s['file']} · page {s['page']}</span>"
                         for s in sources)
        st.markdown(f"**Answer source:** {badges}", unsafe_allow_html=True)
    else:
        st.markdown("<span class='nf-badge'>⚠️ Not found in any policy document</span>",
                    unsafe_allow_html=True)
    with st.expander("View retrieved policy extracts"):
        for i, r in enumerate(retrieved, start=1):
            st.markdown(f"**[{i}] {r['file']} — page {r['page']}** "
                        f"<span class='small-note'>(distance {r['score']:.3f})</span>",
                        unsafe_allow_html=True)
            st.caption(r["text"][:600] + ("..." if len(r["text"]) > 600 else ""))


# Replay chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar=USER_AVATAR if msg["role"] == "user" else BOT_AVATAR):
        st.markdown(msg["content"])
        if msg["role"] == "assistant":
            render_sources(msg["sources"], msg["retrieved"])

# Sample question buttons on an empty chat
clicked, st.session_state.pending = st.session_state.pending, None
if not st.session_state.messages and not clicked:
    st.markdown("##### Try a sample question")
    cols = st.columns(2)
    for i, q in enumerate(SAMPLE_QUESTIONS):
        cols[i % 2].button(q, key=f"sample{i}", use_container_width=True,
                           on_click=ask_sample, args=(q,))

question = st.chat_input("Type your HR policy question ...") or clicked

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user", avatar=USER_AVATAR):
        st.markdown(question)

    with st.chat_message("assistant", avatar=BOT_AVATAR):
        with st.spinner("Searching the policy documents ..."):
            results = rag.retrieve(question, None if scope == "All policies" else scope)

        placeholder = st.empty()
        raw = ""
        for token in rag.stream_answer(question, results, model):
            raw += token
            visible = re.split(r"\n?\s*\**SOURCES?", raw, flags=re.IGNORECASE)[0]
            placeholder.markdown(rag.clean_text(visible) + " ▌")
        answer, used = rag.split_answer(raw, results)
        placeholder.markdown(answer)

        sources = sorted({(d.metadata["source_file"], d.metadata["page"]) for d, _ in used})
        sources = [{"file": f, "page": p} for f, p in sources]
        retrieved = [{"file": d.metadata["source_file"], "page": d.metadata["page"],
                      "score": s, "text": d.page_content} for d, s in results]
        render_sources(sources, retrieved)

    st.session_state.messages.append({"role": "assistant", "content": answer,
                                      "sources": sources, "retrieved": retrieved})

st.markdown("<p class='small-note'>ℹ️ Answers are generated by an AI model from the policy documents. "
            "For final decisions, please confirm with the HR team.</p>", unsafe_allow_html=True)
