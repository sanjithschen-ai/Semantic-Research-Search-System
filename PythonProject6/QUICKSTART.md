# Quick Start Guide - PDF Semantic Search System

## 🚀 Get Started in 5 Minutes

### Step 1: Install Dependencies

```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

### Step 2: Add Your PDFs

```bash
# Create PDF directory and add your PDFs
mkdir pdf_library
# Copy your PDF files into pdf_library/
```

### Step 3: Choose Your Method

#### Option A: Command Line (Simplest)

```bash
python examples.py
```

Follow the interactive menu to:
- Process PDFs
- Search documents
- View statistics

#### Option B: API Server (Recommended for Apps)

```bash
# Terminal 1: Start server
python api_server.py

# Terminal 2: Use client
python client.py
```

Default login:
- Username: `admin`
- Password: `admin123`

#### Option C: Direct Python Usage

```python
from pdf_semantic_search import PDFSemanticSearch

search = PDFSemanticSearch()
search.process_pdfs()
results = search.search("your query here")
```

#### Option D: Docker (Easiest for Production)

```bash
docker-compose up -d
```

Access at: http://localhost:5000

---

## 📖 Common Use Cases

### Use Case 1: Research Paper Search

```python
# For academic papers, use larger chunks
search = PDFSemanticSearch(
    model_name="all-mpnet-base-v2",  # Better for complex text
    chunk_size=1024,
    overlap=100
)
```

### Use Case 2: Quick Document Lookup

```python
# For fast searches, use smaller model
search = PDFSemanticSearch(
    model_name="all-MiniLM-L6-v2",  # Faster
    chunk_size=256,
    overlap=25
)
```

### Use Case 3: Multi-language Documents

```python
# Use multilingual model
search = PDFSemanticSearch(
    model_name="paraphrase-multilingual-MiniLM-L12-v2"
)
```

---

## 🔧 API Quick Reference

### 1. Login
```bash
curl -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

### 2. Upload PDF
```bash
curl -X POST http://localhost:5000/api/upload \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "files=@document.pdf"
```

### 3. Search
```bash
curl -X POST http://localhost:5000/api/search \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query":"machine learning","top_k":5}'
```

### 4. Get Statistics
```bash
curl -X GET http://localhost:5000/api/statistics \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## 🎯 Python API Examples

### Basic Search

```python
from pdf_semantic_search import PDFSemanticSearch

# Initialize
search = PDFSemanticSearch()

# Process PDFs (first time)
search.process_pdfs()

# Search
results = search.search("What is AI?", top_k=5)

for result in results:
    print(f"Source: {result['source']}")
    print(f"Score: {result['similarity_score']:.2%}")
    print(f"Text: {result['text']}\n")
```

### With Custom Client

```python
from client import PDFSearchClient

client = PDFSearchClient()
client.login("admin", "admin123")

# Upload
client.upload_pdfs(["doc1.pdf", "doc2.pdf"])

# Search
results = client.search("quantum computing")
```

---

## ⚠️ Important Notes

1. **First Run**: Downloads ~100MB embedding model (one-time)
2. **PDF Format**: Text-based PDFs only (scanned images not supported by default)
3. **Processing Time**: ~1-2 seconds per page
4. **Memory Usage**: ~500MB baseline + ~1KB per document chunk
5. **Security**: Change default password immediately!

---

## 🐛 Troubleshooting

### Problem: "No text extracted"
**Solution**: PDF might be image-based. Add OCR support:
```bash
pip install pytesseract pdf2image
```

### Problem: "Token expired"
**Solution**: Tokens expire after 24 hours. Login again.

### Problem: Search returns no results
**Solution**: Make sure PDFs are processed:
```python
search.process_pdfs(force_reprocess=True)
```

### Problem: Out of memory
**Solution**: Use smaller embedding model:
```python
search = PDFSemanticSearch(model_name="all-MiniLM-L6-v2")
```

---

## 📚 File Structure

```
project/
├── pdf_semantic_search.py  # Core search system
├── api_server.py           # Flask API server
├── client.py               # API client
├── examples.py             # Usage examples
├── requirements.txt        # Dependencies
├── README.md              # Full documentation
├── pdf_library/           # Your PDFs go here
└── search_data/           # Generated data
    ├── chunks.json        # Text chunks
    ├── faiss.index        # Vector index
    └── doc_hashes.json    # Change detection
```

---

## 🎓 Next Steps

1. ✅ Add your PDFs to `pdf_library/`
2. ✅ Run `python examples.py` to test
3. ✅ Start API server with `python api_server.py`
4. ✅ Build your application using the API
5. ✅ Deploy using Docker for production

---

## 📞 Need Help?

- Check README.md for detailed documentation
- Run examples.py for interactive demos
- Review code comments for implementation details

**Happy Searching! 🔍**
