from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

model = SentenceTransformer("all-MiniLM-L6-v2")

def create_faiss_index(chunks, filename=None):
    if isinstance(chunks[0], dict):
        texts = [chunk["text"] for chunk in chunks]
    else:
        texts = chunks
        chunks = [{"text": text} for text in chunks]

    embeddings = model.encode(texts, convert_to_numpy=True)
    embeddings = np.array(embeddings)

    if embeddings.ndim == 1:
        embeddings = embeddings.reshape(1, -1)

    dim = embeddings.shape[1]

    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)

    metadata = []
    for i, chunk in enumerate(chunks):
        meta = {
            "chunk_id": i,
            "filename": filename,
            "text": chunk["text"] if isinstance(chunk, dict) else chunk
        }

        if isinstance(chunk, dict):
            for key, value in chunk.items():
                if key != "text":
                    meta[key] = value

        metadata.append(meta)

    return index, metadata