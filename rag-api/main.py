from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
import shutil
import uuid
import os
import base64
from dotenv import load_dotenv
from app.ingest import load_and_chunk, parse_image
from app.embeddings import create_faiss_index
from app.query import answer_question

load_dotenv()
app = FastAPI()
UPLOAD_DIR = "data/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
faiss_index = None
metadata_store = []


class QueryRequest(BaseModel):
    question: str
    image_base64: str = None


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    global faiss_index, metadata_store

    file_id = str(uuid.uuid4())
    file_path = f"{UPLOAD_DIR}/{file_id}_{file.filename}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    chunks = load_and_chunk(file_path)

    if not chunks:
        raise HTTPException(status_code=400, detail="No text extracted")

    faiss_index, metadata_store = create_faiss_index(
        chunks,
        filename=file.filename
    )

    return {
        "message": "File uploaded and indexed successfully",
        "filename": file.filename,
        "total_chunks": len(chunks)
    }


@app.post("/query")
async def query_document(request: QueryRequest):
    question = request.question
    image_text = ""

    if request.image_base64:
        try:
            base64_string = request.image_base64
            if ',' in base64_string:
                base64_string = base64_string.split(',', 1)[1]

            image_data = base64.b64decode(base64_string)

            temp_image_path = f"{UPLOAD_DIR}/temp_{uuid.uuid4()}.png"
            with open(temp_image_path, "wb") as f:
                f.write(image_data)

            image_text = parse_image(temp_image_path)

            os.remove(temp_image_path)

            if image_text.strip():
                question = f"{question}\n\nText extracted from image:\n{image_text}"

        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Error processing image: {str(e)}")

    if faiss_index is None or not metadata_store:
        if image_text.strip():
            from app.query import ask_llm
            prompt = f"""
You are an AI assistant.
Answer the following question based on the text extracted from an image.

Text from image:
{image_text}

Question:
{request.question}

Answer:
"""
            answer = ask_llm(prompt)
            return {
                "question": request.question,
                "answer": answer,
                "sources": [{"source": "uploaded_image", "type": "ocr"}],
                "image_text_extracted": image_text[:500]
            }
        else:
            raise HTTPException(
                status_code=400,
                detail="No document uploaded yet"
            )

    result = answer_question(
        question,
        faiss_index,
        metadata_store
    )

    sources = []
    for s in result["sources"]:
        source_info = {
            "filename": s["filename"],
            "chunk_id": s["chunk_id"]
        }

        if "page" in s:
            source_info["page"] = s["page"]

        if "paragraph" in s:
            source_info["paragraph"] = s["paragraph"]

        if "table" in s:
            source_info["table"] = s["table"]
            if "rows" in s:
                source_info["total_rows"] = s["rows"]

        if "location" in s:
            source_info["location"] = s["location"]

        if "sub_chunk" in s:
            source_info["sub_chunk"] = s["sub_chunk"]

        sources.append(source_info)

    response = {
        "question": request.question,
        "answer": result["answer"],
        "sources": sources
    }

    if image_text.strip():
        response["image_text_extracted"] = image_text[:500]

    return response

@app.get("/debug/chunks")
def debug_chunks():
    if not metadata_store:
        return {"error": "No documents uploaded"}

    sample = []
    for m in metadata_store[:3]:
        chunk_info = {
            "chunk_id": m["chunk_id"],
            "filename": m["filename"],
            "text_preview": m["text"][:200]
        }

        if "page" in m:
            chunk_info["page"] = m["page"]
        if "paragraph" in m:
            chunk_info["paragraph"] = m["paragraph"]
        if "table" in m:
            chunk_info["table"] = m["table"]
        if "location" in m:
            chunk_info["location"] = m["location"]

        sample.append(chunk_info)

    return {
        "total_chunks": len(metadata_store),
        "sample_chunks": sample
    }