# PDF Semantic Search System

A production-ready semantic search system for PDF documents using FAISS vector database, with secure REST API and JWT authentication.

## Features

✅ **Semantic Chunking**: Intelligent text chunking based on sentence boundaries
✅ **Vector Embeddings**: Uses SentenceTransformers for high-quality embeddings  
✅ **FAISS Vector Database**: Fast similarity search with persistent storage
✅ **Incremental Updates**: Only processes new or modified PDFs
✅ **Secure API**: JWT authentication with role-based access control
✅ **RESTful Endpoints**: Easy integration with any application
✅ **File Upload**: Upload PDFs via API
✅ **Robust Error Handling**: Comprehensive error management

## System Architecture

```
┌─────────────┐
│   PDFs      │
└──────┬──────┘
       │
       ▼
┌─────────────────────────┐
│  PDF Text Extraction    │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Semantic Chunking      │
│  (chunks.json)          │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Embedding Generation   │
│  (SentenceTransformer)  │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  FAISS Vector Database  │
│  (faiss.index)          │
└─────────────────────────┘
           │
           ▼
┌─────────────────────────┐
│  Similarity Search      │
└─────────────────────────┘
```

## Installation

### 1. Clone or Download the Files

Ensure you have all the following files:
- `pdf_semantic_search.py` - Core search system
- `api_server.py` - Flask API server
- `client.py` - Command-line client
- `requirements.txt` - Python dependencies

### 2. Install Dependencies

```bash
# Create a virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Download NLTK Data

The system will automatically download required NLTK data on first run, but you can do it manually:

```python
python -c "import nltk; nltk.download('punkt')"
```

## Quick Start

### Option 1: Using the API Server (Recommended)

#### Step 1: Start the API Server

```bash
python api_server.py
```

The server will start at `http://localhost:5000`

Default credentials:
- Username: `admin`
- Password: `admin123`
- **⚠️ IMPORTANT: Change this password immediately!**

#### Step 2: Use the Client

In a new terminal:

```bash
python client.py
```

Follow the interactive menu to:
1. Upload PDFs
2. Search documents
3. List documents
4. View statistics

#### Step 3: Or Use API Directly

**Login:**
```bash
curl -X POST http://localhost:5000/api/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

Response:
```json
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "username": "admin",
  "role": "admin"
}
```

**Upload PDF:**
```bash
curl -X POST http://localhost:5000/api/upload \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "files=@document.pdf"
```

**Search:**
```bash
curl -X POST http://localhost:5000/api/search \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "machine learning", "top_k": 5}'
```

### Option 2: Using the Core System Directly

```python
from pdf_semantic_search import PDFSemanticSearch

# Initialize
search_system = PDFSemanticSearch(
    pdf_directory="pdf_library",
    data_directory="search_data"
)

# Process PDFs (place PDFs in pdf_library folder first)
search_system.process_pdfs()

# Search
results = search_system.search("What is machine learning?", top_k=5)

for result in results:
    print(f"Source: {result['source']}")
    print(f"Score: {result['similarity_score']:.4f}")
    print(f"Text: {result['text'][:200]}...")
    print()
```

## API Endpoints

### Public Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/login` | POST | Login and get JWT token |

### Protected Endpoints (Require Authentication)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/upload` | POST | Upload PDF files |
| `/api/search` | POST | Search documents |
| `/api/statistics` | GET | Get system statistics |
| `/api/documents` | GET | List all documents |

### Admin Only Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/register` | POST | Register new user |
| `/api/reprocess` | POST | Reprocess all PDFs |

## Configuration

### Environment Variables

```bash
# Secret key for JWT (generate with: python -c "import secrets; print(secrets.token_hex(32))")
export SECRET_KEY="your-secret-key-here"
```

### Custom Configuration

```python
search_system = PDFSemanticSearch(
    pdf_directory="pdf_library",        # Directory containing PDFs
    data_directory="search_data",       # Directory for processed data
    model_name="all-MiniLM-L6-v2",     # Embedding model
    chunk_size=512,                     # Maximum tokens per chunk
    overlap=50                          # Overlapping tokens between chunks
)
```

### Available Embedding Models

Choose based on your needs:

| Model | Dimension | Speed | Quality |
|-------|-----------|-------|---------|
| `all-MiniLM-L6-v2` | 384 | Fast | Good |
| `all-mpnet-base-v2` | 768 | Medium | Better |
| `multi-qa-mpnet-base-dot-v1` | 768 | Medium | Best for Q&A |

## Security Features

### 1. Authentication
- JWT-based authentication
- Token expiration (24 hours)
- Secure password hashing (bcrypt)

### 2. Authorization
- Role-based access control (admin/user)
- Protected endpoints

### 3. File Security
- Filename sanitization
- File size limits (50MB)
- File type validation
- Secure file handling

### 4. API Security
- CORS enabled
- Request validation
- Error handling without information leakage

## Data Persistence

All data is automatically saved to the `search_data` directory:

```
search_data/
├── chunks.json         # Text chunks with metadata
├── faiss.index         # FAISS vector index
├── metadata.pkl        # Additional metadata
└── doc_hashes.json     # Document hashes for change detection
```

### Incremental Updates

The system intelligently handles updates:
- **New PDFs**: Automatically processed and added
- **Modified PDFs**: Detected via hash comparison and reprocessed
- **Unchanged PDFs**: Skipped to save time
- **FAISS Index**: Automatically updated with new vectors

## Advanced Usage

### Batch Upload via API

```python
import requests

# Login
response = requests.post('http://localhost:5000/api/login', 
    json={'username': 'admin', 'password': 'admin123'})
token = response.json()['token']

# Upload multiple PDFs
files = [
    ('files', open('doc1.pdf', 'rb')),
    ('files', open('doc2.pdf', 'rb')),
    ('files', open('doc3.pdf', 'rb'))
]

response = requests.post('http://localhost:5000/api/upload',
    files=files,
    headers={'Authorization': f'Bearer {token}'})

print(response.json())
```

### Custom Search Client

```python
from client import PDFSearchClient

client = PDFSearchClient(base_url="http://localhost:5000")
client.login("admin", "admin123")

# Upload
client.upload_pdfs(["document.pdf", "report.pdf"])

# Search
results = client.search("artificial intelligence", top_k=10)

for result in results:
    print(f"Document: {result['source']}")
    print(f"Relevance: {result['similarity_score']:.2%}")
    print(f"Content: {result['text']}\n")
```

### Monitoring and Statistics

```python
# Get detailed statistics
stats = search_system.get_statistics()

print(f"Total Documents: {stats['total_documents']}")
print(f"Total Chunks: {stats['total_chunks']}")
print(f"Total Words: {stats['total_words']}")
print(f"FAISS Vectors: {stats['faiss_vectors']}")
print(f"Embedding Dimension: {stats['embedding_dimension']}")
```

## Performance Optimization

### For Large Document Collections (10,000+ PDFs)

1. **Use GPU-accelerated FAISS**:
   ```bash
   pip uninstall faiss-cpu
   pip install faiss-gpu
   ```

2. **Use IVF Index for faster search**:
   ```python
   # In pdf_semantic_search.py, modify _initialize_faiss_index():
   quantizer = faiss.IndexFlatL2(self.embedding_dim)
   self.index = faiss.IndexIVFFlat(quantizer, self.embedding_dim, 100)
   # Train the index with sample data before adding vectors
   ```

3. **Increase chunk size**:
   ```python
   search_system = PDFSemanticSearch(chunk_size=1024)
   ```

4. **Use a smaller embedding model**:
   ```python
   search_system = PDFSemanticSearch(model_name="all-MiniLM-L6-v2")
   ```

## Troubleshooting

### Issue: "No text extracted from PDF"

**Solution**: PDF might be image-based. Install OCR support:
```bash
pip install pytesseract pdf2image
```

### Issue: "Out of memory"

**Solution**: Process PDFs in smaller batches or use a smaller embedding model.

### Issue: "Token expired"

**Solution**: Login again to get a new token. Tokens expire after 24 hours.

### Issue: FAISS index corruption

**Solution**: Delete the `search_data` folder and reprocess all PDFs:
```bash
rm -rf search_data
python api_server.py
# Then reupload PDFs
```

## Testing

### Test the Core System

```python
python pdf_semantic_search.py
```

### Test the API

```bash
# Start server
python api_server.py

# In another terminal, test endpoints
curl http://localhost:5000/api/health
```

### Test with Sample Data

1. Create a `pdf_library` folder
2. Add sample PDFs
3. Run: `python pdf_semantic_search.py`

## Production Deployment

### Security Checklist

- [ ] Change default admin password
- [ ] Set secure SECRET_KEY environment variable
- [ ] Use HTTPS (not HTTP)
- [ ] Enable rate limiting
- [ ] Use proper database for users (not JSON file)
- [ ] Implement logging and monitoring
- [ ] Regular backups of search_data directory
- [ ] Implement API key rotation policy

### Deployment Options

**1. Docker (Recommended)**
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY . .

RUN pip install -r requirements.txt
RUN python -c "import nltk; nltk.download('punkt')"

EXPOSE 5000
CMD ["python", "api_server.py"]
```

**2. Cloud Platforms**
- AWS: EC2 or Lambda
- Google Cloud: Cloud Run or Compute Engine
- Azure: App Service or Container Instances
- Heroku: Direct deployment

**3. Reverse Proxy**
Use Nginx or Apache as reverse proxy for HTTPS:
```nginx
location /api {
    proxy_pass http://localhost:5000;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
}
```

## License

MIT License - Feel free to use in your projects!

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review the code comments
3. Test with sample data

## Contributing

Contributions welcome! Areas for improvement:
- OCR support for scanned PDFs
- Support for more document formats (DOCX, TXT, etc.)
- Advanced chunking strategies
- Query expansion and reranking
- Caching layer for frequent queries
- Admin dashboard UI
- Batch processing API
- Webhook notifications

---

**Happy Searching! 🔍**
