"""
Chat interface over financial data using RAG
"""

from openai import OpenAI
from config import OPENAI_MODEL
from rag.embeddings import embed
from rag.vector_store import UserVectorStore

SYSTEM_PROMPT = """
You are a personal finance analyst.

You are given a context of financial data and a question.
You need to answer the question based on the context.
You need to use the context to answer the question accurately and concisely.
"""

client = OpenAI()


def finance_chat(question: str, user_id: int):
    store = UserVectorStore(user_id)
    q_embedding = embed([question])[0].embedding
    context_chunks = store.search(q_embedding)

    context = "\n".join(chunk.get("text", "") for chunk in context_chunks)

    # Call OpenAI with this context
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
    ]
    response = client.chat.completions.create(model=OPENAI_MODEL, messages=messages)
    return response.choices[0].message.content
