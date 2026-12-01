"""
RAG engine for the Company Policy Assistant.

Pipeline:
    policy PDFs -> pypdf (one Document per page)
               -> RecursiveCharacterTextSplitter (chunks)
               -> Ollama embeddings (nomic-embed-text)
               -> ChromaDB (persistent, file name + page stored as metadata)
    question   -> retrieve top-k chunks -> prompt -> Llama 3.2 (Ollama)
               -> answer + source policy file(s) and page numbers
"""
from __future__ import annotations

import re
import shutil
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

BASE_DIR = Path(__file__).resolve().parent
POLICY_DIR = BASE_DIR / "policies"
DB_DIR = BASE_DIR / "chroma_db"
COLLECTION = "company_policies"

EMBED_MODEL = "nomic-embed-text"
DEFAULT_LLM = "llama3.2"
CHUNK_SIZE = 900
CHUNK_OVERLAP = 150
TOP_K = 4

NOT_FOUND = "I could not find this in the company policy documents."

SYSTEM_PROMPT = """You are the HR Policy Assistant of Nimbus Technologies.
Answer the employee's question using ONLY the policy extracts given below.

Rules:
1. Use only facts from the extracts. Never guess or use outside knowledge.
2. Quote exact numbers (days, rupees, limits, deadlines) as written in the extracts.
3. For yes/no or eligibility questions: first state the policy rule, then compare
   the employee's numbers with the rule (for example: "3 days is more than 2 days"),
   and only then give the conclusion. For simple factual questions just give the fact;
   do not comment on details the employee did not mention.
4. Keep the answer short: 2 to 5 sentences or a few bullet points.
   Do not mention extract numbers like [1] inside the answer text.
5. If the extracts do not contain the answer, reply exactly:
   "{not_found} Please contact the HR helpdesk at hr.helpdesk@nimbustech.example."
6. On the last line write the extract numbers you used, like: SOURCES: [1] or SOURCES: [1, 3]
   If you could not answer, write: SOURCES: none

Policy extracts:
{context}"""

PROMPT = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    ("human", "{question}"),
])


def _policy_name(file_name: str) -> str:
    """'Travel_Policy.pdf' -> 'Travel Policy'"""
    return Path(file_name).stem.replace("_", " ")


# ---------------------------------------------------------------------------
# Indexing
# ---------------------------------------------------------------------------
def get_embeddings() -> OllamaEmbeddings:
    return OllamaEmbeddings(model=EMBED_MODEL)


def get_vectorstore() -> Chroma:
    return Chroma(collection_name=COLLECTION,
                  embedding_function=get_embeddings(),
                  persist_directory=str(DB_DIR))


def load_and_split(pdf_path: Path) -> list[Document]:
    """Load one PDF and split it into chunks, tagging each chunk with its file name."""
    reader = PdfReader(str(pdf_path))
    pages = [Document(page_content=page.extract_text() or "", metadata={"page": i})
             for i, page in enumerate(reader.pages)]
    splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE,
                                              chunk_overlap=CHUNK_OVERLAP)
    chunks = splitter.split_documents(pages)
    for i, chunk in enumerate(chunks):
        chunk.metadata = {
            "source_file": pdf_path.name,                     # e.g. Leave_Policy.pdf
            "policy": _policy_name(pdf_path.name),            # e.g. Leave Policy
            "page": int(chunk.metadata.get("page", 0)) + 1,   # 1-based page number
            "chunk_id": f"{pdf_path.name}#{i}",
        }
    return chunks


def add_pdf(pdf_path: Path, store: Chroma | None = None) -> int:
    """Add (or replace) one PDF in the vector store. Returns number of chunks."""
    store = store or get_vectorstore()
    store.delete(where={"source_file": pdf_path.name})        # avoid duplicates
    chunks = load_and_split(pdf_path)
    if chunks:
        store.add_documents(chunks, ids=[c.metadata["chunk_id"] for c in chunks])
    return len(chunks)


def build_index(rebuild: bool = False) -> dict[str, int]:
    """Index every PDF in the policies/ folder. Returns {file_name: chunk_count}."""
    if rebuild and DB_DIR.exists():
        shutil.rmtree(DB_DIR, ignore_errors=True)
    store = get_vectorstore()
    return {pdf.name: add_pdf(pdf, store) for pdf in sorted(POLICY_DIR.glob("*.pdf"))}


def indexed_files() -> dict[str, int]:
    """Return {file_name: chunk_count} for what is currently stored in ChromaDB."""
    if not DB_DIR.exists():
        return {}
    data = get_vectorstore().get(include=["metadatas"])
    counts: dict[str, int] = {}
    for meta in data["metadatas"]:
        counts[meta["source_file"]] = counts.get(meta["source_file"], 0) + 1
    return dict(sorted(counts.items()))


# ---------------------------------------------------------------------------
# Question answering
# ---------------------------------------------------------------------------
def retrieve(question: str, policy_filter: str | None = None, k: int = TOP_K):
    """Return a list of (Document, distance) for the top-k matching chunks."""
    where = {"source_file": policy_filter} if policy_filter else None
    return get_vectorstore().similarity_search_with_score(question, k=k, filter=where)


def format_context(results) -> str:
    blocks = []
    for n, (doc, _score) in enumerate(results, start=1):
        m = doc.metadata
        blocks.append(f"[{n}] File: {m['source_file']} (page {m['page']})\n{doc.page_content.strip()}")
    return "\n\n".join(blocks)


def get_llm(model: str = DEFAULT_LLM) -> ChatOllama:
    return ChatOllama(model=model, temperature=0.1, seed=42,
                      num_predict=350, num_ctx=4096)


def build_messages(question: str, results):
    return PROMPT.format_messages(context=format_context(results),
                                  question=question, not_found=NOT_FOUND)


def clean_text(text: str) -> str:
    """Small models sometimes write "According to policy extract [1], ..." - tidy that up."""
    text = re.sub(r"(?i)according to (the )?policy (extract|rule)s?\s*(\[[\d,\s]+\]|[\d.]+[^,]*)?,\s*",
                  "As per the policy, ", text)
    return re.sub(r"\s*\[\d+(?:,\s*\d+)*\]", "", text)


def split_answer(raw: str, results):
    """Separate the answer text from the 'SOURCES:' line and map numbers to documents.

    Returns (clean_answer, used_results). If the model did not list sources, the
    top-ranked chunk is used. If the answer is 'not found', no source is shown.
    """
    match = re.search(r"SOURCES?\s*:\s*(.*)\s*$", raw, flags=re.IGNORECASE | re.DOTALL)
    answer = raw[:match.start()].strip() if match else raw.strip()
    answer = clean_text(answer.rstrip("*").strip())

    if NOT_FOUND.lower()[:30] in answer.lower():
        return answer, []

    used = []
    if match:
        for num in re.findall(r"\d+", match.group(1)):
            idx = int(num) - 1
            if 0 <= idx < len(results) and results[idx] not in used:
                used.append(results[idx])
    if not used and results:
        used = [results[0]]
    return answer, used


def stream_answer(question: str, results, model: str = DEFAULT_LLM):
    """Yield the answer token by token (used by the Streamlit UI)."""
    for chunk in get_llm(model).stream(build_messages(question, results)):
        yield chunk.content


def ask(question: str, policy_filter: str | None = None, model: str = DEFAULT_LLM) -> dict:
    """Non-streaming helper used by the test script."""
    results = retrieve(question, policy_filter)
    raw = get_llm(model).invoke(build_messages(question, results)).content
    answer, used = split_answer(raw, results)
    return {
        "question": question,
        "answer": answer,
        "sources": sorted({(d.metadata["source_file"], d.metadata["page"]) for d, _ in used}),
        "retrieved": [(d.metadata["source_file"], d.metadata["page"], round(s, 3)) for d, s in results],
    }


if __name__ == "__main__":
    print("Indexing policies ...")
    for name, n in build_index(rebuild=True).items():
        print(f"  {name}: {n} chunks")
