# Smart RAG API - Generative AI & Chatbot Development

A production-ready FastAPI application that implements Retrieval-Augmented Generation (RAG) for answering questions based on multiple document types including PDFs, Word files, images (OCR), text files, CSVs, and SQLite databases. Supports both text and image-based questions with rich source metadata.
## ✨ Features

### Core Features
- **Multi-format document upload** via REST API
- **Intelligent text extraction** with format-specific parsers
- **Advanced chunking** with overlap and metadata preservation
- **Vector embeddings** using SentenceTransformers (all-MiniLM-L6-v2)
- **FAISS indexing** for fast similarity search
- **Image-based questions** via base64 encoded images with OCR
- **Rich source attribution** with page numbers, tables, and locations
- **OpenAI GPT integration** for natural language answers (GPT-3.5-Turbo/GPT-4)

### Supported File Types
| Format | Parser | Metadata |
|--------|--------|----------|
| `.pdf` | pdfplumber | Page numbers |
| `.docx` | python-docx | Paragraph numbers |
| `.txt` | Built-in | Full document |
| `.jpg`, `.png` | pytesseract (OCR) | Image location |
| `.csv` | pandas | Table structure |
| `.db` (SQLite) | sqlite3 + pandas | Table names, row counts |

## 📁 Project Structure
```
rag-api/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI endpoints
│   ├── ingest.py         # Document parsing & chunking
│   ├── embeddings.py     # Vector embeddings & FAISS
│   └── query.py          # RAG query logic & OpenAI
├── data/
│   └── uploads/          # Uploaded documents storage
├── .env                  # API keys (not in repo)
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## 🚀 Quick Start

### Prerequisites

- Python ≥ 3.10
- OpenAI API Key (with credits)
- Tesseract OCR (for image processing)
  - **Windows**: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)
  - **macOS**: `brew install tesseract`
  - **Linux**: `sudo apt-get install tesseract-ocr`

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/rajibxiii/excel-rag.git
cd rag-api
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure environment**

Create a `.env` file in the project root:
```env
# OpenAI API Configuration
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxx

# Embedding Model (optional - uses default if not set)
EMBEDDING_MODEL=all-MiniLM-L6-v2

# Tesseract Path (Windows only - update if needed)
TESSERACT_PATH=C:\Program Files\Tesseract-OCR\tesseract.exe
```

**Get OpenAI API Key:**
1. Visit [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)
2. Sign up or log in
3. Create a new API key
4. Add credits to your account ($5 minimum recommended)
5. Copy the key to your `.env` file

### Running the Application

**Start the server:**
```bash
uvicorn app.main:app --reload
```

**Or:**
```bash
python -m uvicorn app.main:app --reload
```

**Access:**
- API: `http://localhost:8000`
- Interactive Docs: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 📡 API Endpoints

### 1. Upload Document

**`POST /upload`**

Upload and index a document for querying.

**Request:**
```bash
curl -X POST "http://localhost:8000/upload" \
  -F "file=@path/to/document.pdf"
```

**Response:**
```json
{
  "message": "File uploaded and indexed successfully",
  "filename": "document.pdf",
  "total_chunks": 45
}
```

**Supported formats:** `.pdf`, `.docx`, `.txt`, `.jpg`, `.png`, `.csv`, `.db`

---

### 2. Query Documents (Text Only)

**`POST /query`**

Ask questions about uploaded documents.

**Request:**
```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What are the payment terms mentioned in the invoice?"
  }'
```

**Response:**
```json
{
  "question": "What are the payment terms mentioned in the invoice?",
  "answer": "The payment terms are Net 30 days from the invoice date, with a 2% discount for early payment within 10 days.",
  "sources": [
    {
      "filename": "invoice.pdf",
      "chunk_id": 3,
      "page": 2
    }
  ]
}
```

---

### 3. Query with Image (OCR Support)

**`POST /query`**

Ask questions with an image attachment (e.g., scanned documents, diagrams).

**Request:**
```bash
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is written in this image?",
    "image_base64": "data:image/png;base64,iVBORw0KGgoAAAANS..."
  }'
```

**Response:**
```json
{
  "question": "What is written in this image?",
  "answer": "The image contains a product specification sheet showing Model X-500 with dimensions 10x5x3 inches.",
  "sources": [
    {
      "source": "uploaded_image",
      "type": "ocr"
    }
  ],
  "image_text_extracted": "Product Specification\nModel: X-500\nDimensions: 10\" x 5\" x 3\"..."
}
```

**Note:** Image should be base64 encoded. The API automatically performs OCR and integrates the extracted text with your question.

---

### 4. Debug Chunks

**`GET /debug/chunks`**

View indexed chunks for debugging.

**Request:**
```bash
curl -X GET "http://localhost:8000/debug/chunks"
```

**Response:**
```json
{
  "total_chunks": 45,
  "sample_chunks": [
    {
      "chunk_id": 0,
      "filename": "report.pdf",
      "page": 1,
      "text_preview": "Executive Summary\n\nThis report provides an overview of..."
    },
    {
      "chunk_id": 1,
      "filename": "data.db",
      "table": "employees",
      "text_preview": "Table: employees\nTotal Rows: 150\nColumns: id (INTEGER)..."
    }
  ]
}
```

## 🧪 Sample Workflow

### Example 1: PDF Question Answering
```bash
# 1. Upload a PDF
curl -X POST "http://localhost:8000/upload" \
  -F "file=@financial_report.pdf"

# Response: {"message": "File uploaded...", "total_chunks": 52}

# 2. Ask a question
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"question": "What was the Q3 revenue?"}'

# Response: 
# {
#   "answer": "The Q3 revenue was $2.5 million...",
#   "sources": [{"filename": "financial_report.pdf", "page": 5}]
# }
```

### Example 2: Image OCR Query
```bash
# Query with an image (scanned receipt)
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the total amount on this receipt?",
    "image_base64": "data:image/jpeg;base64,/9j/4AAQSkZJRg..."
  }'

# Response includes OCR-extracted text and answer
```

### Example 3: SQLite Database Query
```bash
# 1. Upload database
curl -X POST "http://localhost:8000/upload" \
  -F "file=@company_data.db"

# 2. Query the data
curl -X POST "http://localhost:8000/query" \
  -H "Content-Type: application/json" \
  -d '{"question": "How many employees are in Engineering?"}'

# Response includes table metadata and answer
```

## 🔧 How It Works

### RAG Pipeline

1. **Document Upload** → File saved to `data/uploads/`
2. **Parsing** → Format-specific parser extracts text with metadata
3. **Chunking** → Text split into overlapping chunks (500 chars, 100 overlap)
4. **Embedding** → SentenceTransformer generates vector embeddings
5. **Indexing** → FAISS stores vectors with metadata
6. **Query** → User question embedded and compared via cosine similarity
7. **Context Building** → Top-k relevant chunks retrieved
8. **LLM Prompting** → Context + question sent to OpenAI GPT
9. **Response** → Answer returned with source attribution

### Image OCR Flow

1. **Base64 Decode** → Image data extracted
2. **OCR Processing** → Tesseract extracts text
3. **Context Integration** → OCR text appended to question
4. **RAG Query** → Standard RAG flow with enhanced context

## 📦 Requirements
```txt
fastapi==0.115.6
uvicorn==0.34.0
python-multipart==0.0.20
pydantic==2.10.5
python-dotenv==1.0.1

# Document Parsing
pdfplumber==0.11.5
python-docx==1.1.2
pytesseract==0.3.13
Pillow==11.1.0
pandas==2.2.3

# Embeddings & Vector Store
sentence-transformers==3.3.1
faiss-cpu==1.9.0.post1
numpy==2.2.1

# LLM Integration
openai==1.59.7
```

## 🎓 Assignment Compliance

### Core Requirements (85%)

| Requirement | Status | Implementation |
|------------|--------|----------------|
| **Document Ingestion (20%)** | ✅ | PDF, DOCX, TXT, JPG, PNG, CSV, SQLite DB |
| **Embeddings + Storage (20%)** | ✅ | SentenceTransformers + FAISS with metadata |
| **Question Endpoint (20%)** | ✅ | `/query` with vector search + OpenAI GPT |
| **Image OCR Handling (15%)** | ✅ | Base64 image support with pytesseract |
| **API Design (15%)** | ✅ | FastAPI, async, error handling |

### Bonus Features (15%)

- ✅ **Image+text multimodal support** via base64 OCR
- ✅ **Multi-document querying** via global FAISS index
- ✅ **Rich metadata** (page numbers, tables, locations)
- ✅ **OpenAI GPT-3.5/GPT-4 integration** for high-quality answers
- ⚪ Docker containerization (not implemented)
- ⚪ LangChain integration (not implemented)
- ⚪ Streamlit frontend (not implemented)

## 🛠️ Configuration Options

### LLM Model Selection

Edit `app/query.py` to switch between GPT models:
```python
# For faster, cheaper responses (recommended for testing)
model="gpt-3.5-turbo"

# For higher quality answers (more expensive)
model="gpt-4"

# For latest model with better performance
model="gpt-4-turbo-preview"
```

### Chunking Parameters

Edit `app/ingest.py`:
```python
def chunk_text_with_metadata(chunks_with_meta, chunk_size=500, overlap=100):
    # Adjust chunk_size and overlap as needed
```

### Embedding Model

Change in `.env`:
```env
EMBEDDING_MODEL=all-MiniLM-L6-v2
# Or use: paraphrase-MiniLM-L6-v2, all-mpnet-base-v2
```

## 🐛 Troubleshooting

### OpenAI API Key Error
```
Error: Invalid API key
```
**Solution:**
- Verify key in `.env` starts with `sk-proj-` or `sk-`
- Check you have credits: [https://platform.openai.com/account/billing](https://platform.openai.com/account/billing)
- Ensure no extra spaces in the `.env` file

### Rate Limit Error
```
Error: Rate limit exceeded
```
**Solution:**
- Wait a few seconds and retry
- Upgrade to a paid tier for higher limits
- Reduce number of requests

### Tesseract Not Found
```bash
# Windows: Update path in ingest.py
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Linux/Mac: Install via package manager
brew install tesseract  # macOS
sudo apt-get install tesseract-ocr  # Ubuntu
```

### Base64 Padding Error
Ensure image includes data URL prefix:
```
data:image/png;base64,iVBORw0KGgo...
```
The API automatically handles both formats.

### Out of Memory (FAISS)
For large document sets, consider:
- Reducing chunk_size
- Using FAISS clustering (IndexIVFFlat)
- Implementing document-level indexing

## 📝 Notes

- **Security**: Keep `.env` file out of version control (add to `.gitignore`)
- **Performance**: FAISS IndexFlatL2 is exact but memory-intensive
- **Scalability**: Consider IndexIVFFlat for >10k documents
- **OCR Quality**: Clean, high-contrast images work best
- **OpenAI Limits**: Free tier has rate limits; paid tier recommended for production

## 👤 Author

**Muhammad Rajib**  
Generative AI & Chatbot Development  
Python RAG API Implementation with OpenAI GPT

---

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [OpenAI API Documentation](https://platform.openai.com/docs/api-reference)
- [FAISS Documentation](https://faiss.ai/)
- [SentenceTransformers](https://www.sbert.net/)
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract)

---