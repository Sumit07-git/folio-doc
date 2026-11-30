from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from ..config import *
from .loader import SUPPORTED, load

embeddings = OllamaEmbeddings(model=EMBED_MODEL)
llm = ChatOllama(model=LLM_MODEL, temperature=0.2)
splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)

PROMPT = ChatPromptTemplate.from_messages([
    ("system", "You answer questions about a user's document. Use ONLY the context below. "
               "If the answer is not in the context, say you could not find it in the document.\n\n"
               "Context:\n{context}"),
    ("human", "{question}"),
])


def _store(doc_id):
    return Chroma(collection_name=f"doc_{doc_id}", embedding_function=embeddings,
                  persist_directory=str(VECTOR_DIR))


def ingest(path, doc_id):
    pages = load(path)
    chunks = splitter.split_documents(pages)
    _store(doc_id).add_documents(chunks)
    return len(pages), len(chunks)


def delete_vectors(doc_id):
    try:
        _store(doc_id).delete_collection()
    except Exception:
        pass


def retrieve(doc_id, question):
    return _store(doc_id).similarity_search(question, k=TOP_K)


def stream_answer(question, docs):
    context = "\n\n".join(d.page_content for d in docs)
    for chunk in (PROMPT | llm).stream({"context": context, "question": question}):
        yield chunk.content
