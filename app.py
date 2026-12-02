import uuid
import chromadb
import fitz  # PyMuPDF
import ollama
import streamlit as st

LLM_MODEL = "qwen2.5:14b"
EMBED_MODEL = "nomic-embed-text"
CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
TOP_K = 4

st.set_page_config(
    page_title="Private Local RAG Assistant",
    page_icon="🔒",
    layout="wide",
)


@st.cache_resource
def get_chroma_collection():
    client = chromadb.Client()
    return client.get_or_create_collection(name="local_pdf_knowledge")


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    chunks = []
    start = 0
    text_length = len(text)
    while start < text_length:
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += chunk_size - overlap
    return chunks


def index_pdf_file(uploaded_file, collection) -> int:
    pdf_bytes = uploaded_file.read()
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")

    all_chunks = []
    metadatas = []
    ids = []

    for page_idx, page in enumerate(doc):
        page_text = page.get_text("text").strip()
        if not page_text:
            continue
        page_chunks = chunk_text(page_text)
        for chunk in page_chunks:
            all_chunks.append(chunk)
            metadatas.append({"source": uploaded_file.name, "page": page_idx + 1})
            ids.append(str(uuid.uuid4()))

    if not all_chunks:
        return 0

    embed_response = ollama.embed(model=EMBED_MODEL, input=all_chunks)
    collection.add(
        ids=ids,
        embeddings=embed_response["embeddings"],
        documents=all_chunks,
        metadatas=metadatas,
    )
    return len(all_chunks)


def retrieve_context(query: str, collection, top_k: int = TOP_K) -> list[dict]:
    if collection.count() == 0:
        return []

    query_embedding = ollama.embed(model=EMBED_MODEL, input=[query])["embeddings"][0]
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, collection.count()),
    )

    retrieved = []
    for doc_text, meta in zip(results["documents"][0], results["metadatas"][0]):
        retrieved.append({
            "text": doc_text,
            "source": meta["source"],
            "page": meta["page"],
        })
    return retrieved


def stream_grounded_response(query: str, contexts: list[dict]):
    formatted_context = "\n\n---\n\n".join(
        f"[Source: {c['source']}, Page {c['page']}]\n{c['text']}" for c in contexts
    )

    prompt = (
        "You are a precise enterprise document assistant. Answer the user's question "
        "using ONLY the provided context snippets below. "
        "Cite the exact source filename and page number (e.g., [nexuscorp_handbook.pdf, Page 1]) "
        "for every fact you state. If the answer cannot be found in the context, state clearly "
        "that the uploaded documents do not contain that information.\n\n"
        f"CONTEXT:\n{formatted_context}\n\n"
        f"QUESTION: {query}"
    )

    stream = ollama.chat(
        model=LLM_MODEL,
        messages=[{"role": "user", "content": prompt}],
        stream=True,
        options={"temperature": 0.1},
    )
    for chunk in stream:
        yield chunk["message"]["content"]


def main():
    collection = get_chroma_collection()

    if "indexed_files" not in st.session_state:
        st.session_state.indexed_files = set()
    if "messages" not in st.session_state:
        st.session_state.messages = []

    with st.sidebar:
        st.header("📄 Document Knowledge Base")
        st.caption(f"LLM: `{LLM_MODEL}` | Embeddings: `{EMBED_MODEL}`")

        uploaded_files = st.file_uploader(
            "Upload PDF documents",
            type=["pdf"],
            accept_multiple_files=True,
        )

        if uploaded_files:
            for file in uploaded_files:
                if file.name not in st.session_state.indexed_files:
                    with st.spinner(f"Indexing {file.name}..."):
                        num_chunks = index_pdf_file(file, collection)
                        st.session_state.indexed_files.add(file.name)
                        st.success(f"Indexed {file.name} ({num_chunks} chunks)")

        if st.session_state.indexed_files:
            st.subheader("Active Documents")
            for fname in sorted(st.session_state.indexed_files):
                st.markdown(f"- `{fname}`")

        if st.button("Clear Chat History", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

    st.title("🔒 Private Local RAG Assistant")
    st.markdown(
        "Ask questions across your local PDF documents with **100% offline inference** "
        "and verifiable page-level citations."
    )

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if "sources" in msg and msg["sources"]:
                with st.expander("View Retrieved Sources"):
                    for idx, src in enumerate(msg["sources"], start=1):
                        st.markdown(f"**{idx}. {src['source']} (Page {src['page']})**")
                        st.caption(src["text"])

    if user_query := st.chat_input("Ask a question about your uploaded PDFs..."):
        if collection.count() == 0:
            st.warning("Please upload at least one PDF document in the sidebar first.")
            return

        st.session_state.messages.append({"role": "user", "content": user_query})
        with st.chat_message("user"):
            st.markdown(user_query)

        with st.chat_message("assistant"):
            contexts = retrieve_context(user_query, collection)
            full_response = st.write_stream(stream_grounded_response(user_query, contexts))

            with st.expander("View Retrieved Sources"):
                for idx, src in enumerate(contexts, start=1):
                    st.markdown(f"**{idx}. {src['source']} (Page {src['page']})**")
                    st.caption(src["text"])

        st.session_state.messages.append({
            "role": "assistant",
            "content": full_response,
            "sources": contexts,
        })


if __name__ == "__main__":
    main()