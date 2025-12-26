import numpy as np
from sentence_transformers import SentenceTransformer
import os
from openai import OpenAI

model = SentenceTransformer("all-MiniLM-L6-v2")
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def answer_question(question, faiss_index, metadata_store, top_k=3):
    question_embedding = model.encode([question], convert_to_numpy=True)
    question_embedding = np.array(question_embedding).astype('float32')

    distances, indices = faiss_index.search(question_embedding, top_k)

    relevant_chunks = []
    sources = []

    for idx in indices[0]:
        if idx < len(metadata_store):
            chunk_meta = metadata_store[idx]
            relevant_chunks.append(chunk_meta["text"])
            sources.append(chunk_meta)

    context = "\n\n".join(relevant_chunks)

    prompt = f"""You are a helpful AI assistant. Answer the question based on the context provided below.

Context:
{context}

Question: {question}

Answer the question accurately based on the context. If the context doesn't contain enough information to answer the question, say so clearly."""

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system",
             "content": "You are a helpful assistant that answers questions based on provided context."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3,
        max_tokens=500
    )

    answer = response.choices[0].message.content

    return {
        "answer": answer,
        "sources": sources
    }


def ask_llm(prompt):
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3,
        max_tokens=500
    )

    return response.choices[0].message.content