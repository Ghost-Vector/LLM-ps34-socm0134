# 🏢 Company Policy Assistant (PS 34)

**GenAI (LLM) Mini Project, Problem Statement 34**

A RAG (Retrieval-Augmented Generation) chatbot that answers employee questions on **leave, travel and reimbursement** using the company's HR policy PDFs. Every answer shows **which policy file (and page)** it came from.

![Answer with source](screenshots/02_leave_answer_with_source.png)

## Problem statement

Employees can't find HR policy details. Build a bot that answers leave, travel and reimbursement questions from policy documents.
*Approach:* load several policy PDFs into ChromaDB with the file name as metadata, then use RAG chat to answer and show which policy file the answer came from.

## Features

- Answers only from the policy documents. Questions outside the policies get *"I could not find this…"* plus the HR helpdesk contact.
- Shows the **source policy file and page number** for each answer.
- **"View retrieved policy extracts"** shows the exact chunks the answer was based on.
- **Search in** filter limits retrieval to one policy file, using a ChromaDB metadata filter.
- **Add a policy PDF** from the sidebar. It is indexed immediately.
- Runs **fully locally** with Ollama: no paid API key and no data leaves the computer.

## Tech stack

| Part | Tool |
|---|---|
| Language | Python 3.12 |
| UI | Streamlit (chat UI with `st.chat_input` + session state) |
| LLM | Llama 3.2 (3B) via Ollama (`qwen2.5:3b` selectable) |
| Embeddings | `nomic-embed-text` via Ollama |
| Vector DB | ChromaDB (persistent, metadata: `source_file`, `policy`, `page`) |
| Framework | LangChain (`langchain-ollama`, `langchain-chroma`, text splitter) |
| PDF reading | pypdf |

## How it works

```
policies/*.pdf ──► pypdf (page text) ──► RecursiveCharacterTextSplitter (900 chars, 150 overlap)
                 ──► nomic-embed-text embeddings ──► ChromaDB  [metadata: file name + page]

question ──► top-4 similar chunks from ChromaDB ──► prompt (answer only from extracts,
         list SOURCES) ──► Llama 3.2 ──► answer + source policy file & page
```

## How to run

1. Install [Ollama](https://ollama.com) and pull the two models:
   ```bash
   ollama pull llama3.2
   ollama pull nomic-embed-text
   ```
2. Install the Python packages:
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows  (Linux/Mac: source venv/bin/activate)
   pip install -r requirements.txt
   ```
3. Start the app:
   ```bash
   streamlit run app.py
   ```
   On first run, the policy PDFs in `policies/` are indexed into ChromaDB automatically (about 10 seconds).

Optional:
```bash
python scripts/create_sample_policies.py   # re-create the sample policy PDFs
python rag_engine.py                       # rebuild the ChromaDB index from the terminal
python scripts/test_questions.py           # run 10 test questions -> test_results.md
```

## Project structure

```
├── app.py                         # Streamlit chat UI
├── rag_engine.py                  # indexing, retrieval, prompt, LLM call, source mapping
├── policies/                      # policy PDFs (Leave, Travel, Reimbursement, Work From Home)
├── scripts/
│   ├── create_sample_policies.py  # generates the sample policy PDFs
│   └── test_questions.py          # 10-question evaluation
├── test_results.md                # output of the evaluation
├── screenshots/
├── .streamlit/config.toml
└── requirements.txt
```

## Testing

10 employee questions were tested: 9 answerable from different policies, and 1 that is in no policy.
Result: **10/10 correct source file and 10/10 correct answers.** See [test_results.md](test_results.md).

## Screenshots

| Home | Not-found handling |
|---|---|
| ![Home](screenshots/01_home_screen.png) | ![Not found](screenshots/05_not_found_answer.png) |

| Travel answer | Retrieved extracts |
|---|---|
| ![Travel](screenshots/03_travel_answer_with_source.png) | ![Extracts](screenshots/04_retrieved_policy_extracts.png) |

> The company *Nimbus Technologies Pvt. Ltd.* and its policies are fictional sample data created for this project.
