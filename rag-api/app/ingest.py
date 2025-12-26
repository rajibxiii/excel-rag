import pdfplumber

def parse_pdf(path):
    page_chunks = []
    with pdfplumber.open(path) as pdf:
        for page_num, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                page_chunks.append({
                    "text": text,
                    "page": page_num
                })
    return page_chunks

from docx import Document

def parse_docx(path):
    doc = Document(path)
    chunks = []
    for idx, para in enumerate(doc.paragraphs, start=1):
        if para.text.strip():
            chunks.append({
                "text": para.text,
                "paragraph": idx
            })
    return chunks

def parse_txt(path):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    return [{"text": text, "location": "full document"}]

import pytesseract

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

from PIL import Image

def parse_image(path):
    img = Image.open(path)
    text = pytesseract.image_to_string(img)
    return [{"text": text, "location": "image"}]

import pandas as pd

def parse_csv(path):
    df = pd.read_csv(path)
    return [{"text": df.to_string(), "location": "full table"}]

import sqlite3

def parse_sqlite_db(path):
    chunks = []

    try:
        conn = sqlite3.connect(path)
        cursor = conn.cursor()

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()

        for table_name in tables:
            table_name = table_name[0]

            if table_name.startswith('sqlite_'):
                continue

            try:
                cursor.execute(f"PRAGMA table_info({table_name})")
                columns_info = cursor.fetchall()
                column_names = [col[1] for col in columns_info]
                column_types = [col[2] for col in columns_info]

                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                row_count = cursor.fetchone()[0]

                df = pd.read_sql_query(f"SELECT * FROM {table_name} LIMIT 100", conn)

                text_chunk = f"Table: {table_name}\n"
                text_chunk += f"Total Rows: {row_count}\n"
                text_chunk += f"Columns: {', '.join([f'{name} ({dtype})' for name, dtype in zip(column_names, column_types)])}\n\n"
                text_chunk += "Sample Data:\n"
                text_chunk += df.to_string(index=False)

                numeric_cols = df.select_dtypes(include=['number']).columns
                if len(numeric_cols) > 0:
                    text_chunk += "\n\nNumeric Column Statistics:\n"
                    text_chunk += df[numeric_cols].describe().to_string()

                chunks.append({
                    "text": text_chunk,
                    "table": table_name,
                    "rows": row_count
                })

            except Exception as e:
                print(f"Warning: Could not process table {table_name}: {str(e)}")
                continue

        conn.close()

        if not chunks:
            raise ValueError("No valid tables found in database")

        return chunks

    except Exception as e:
        raise ValueError(f"Error reading SQLite database: {str(e)}")

def chunk_text_with_metadata(chunks_with_meta, chunk_size=500, overlap=100):
    result = []

    for item in chunks_with_meta:
        text = item["text"]
        metadata = {k: v for k, v in item.items() if k != "text"}

        start = 0
        sub_chunk_id = 0

        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end]

            chunk_meta = metadata.copy()
            if len(text) > chunk_size:
                chunk_meta["sub_chunk"] = sub_chunk_id

            result.append({
                "text": chunk_text,
                **chunk_meta
            })

            start += chunk_size - overlap
            sub_chunk_id += 1

    return result

def load_and_chunk(path):
    if path.endswith(".pdf"):
        chunks_with_meta = parse_pdf(path)
    elif path.endswith(".docx"):
        chunks_with_meta = parse_docx(path)
    elif path.endswith(".txt"):
        chunks_with_meta = parse_txt(path)
    elif path.endswith((".jpg", ".png")):
        chunks_with_meta = parse_image(path)
    elif path.endswith(".csv"):
        chunks_with_meta = parse_csv(path)
    elif path.endswith(".db"):
        return parse_sqlite_db(path)
    else:
        raise ValueError("Unsupported file type")

    return chunk_text_with_metadata(chunks_with_meta)