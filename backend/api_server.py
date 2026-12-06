"""
Flask API Server v3
Supports query expansion, MMR, and reranking toggles
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import os
import json
from datetime import datetime, timedelta
from functools import wraps
import secrets

from pdf_semantic_search import PDFSemanticSearch

app = Flask(__name__)
CORS(app)

app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', secrets.token_hex(32))
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024
app.config['UPLOAD_FOLDER'] = 'pdf_library'

# Initialize search system
search_system = PDFSemanticSearch(
    pdf_directory="pdf_library",
    data_directory="search_data",
    model_name="all-MiniLM-L6-v2",
    reranker_model="cross-encoder/ms-marco-MiniLM-L-6-v2",
    mmr_lambda=0.7,
    query_expansion_terms=3
)

USERS_FILE = 'users.json'

def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)

if not os.path.exists(USERS_FILE):
    save_users({
        "admin": {
            "password": generate_password_hash("admin123"),
            "role": "admin",
            "created_at": datetime.now().isoformat()
        }
    })


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if not token:
            return jsonify({'message': 'Token is missing'}), 401
        try:
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user = data['username']
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': 'Invalid token'}), 401
        return f(current_user, *args, **kwargs)
    return decorated


def admin_required(f):
    @wraps(f)
    @token_required
    def decorated(current_user, *args, **kwargs):
        users = load_users()
        if users.get(current_user, {}).get('role') != 'admin':
            return jsonify({'message': 'Admin access required'}), 403
        return f(current_user, *args, **kwargs)
    return decorated


@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'message': 'Username and password required'}), 400

    users = load_users()

    print("Entered username:", username)
    print("Stored users:", users)
    print("Password entered:", password)

    if username not in users or not check_password_hash(users[username]['password'], password):
        return jsonify({'message': 'Invalid credentials'}), 401

    token = jwt.encode({
        'username': username,
        'role': users[username]['role'],
        'exp': datetime.utcnow() + timedelta(hours=24)
    }, app.config['SECRET_KEY'], algorithm='HS256')

    return jsonify({'token': token, 'username': username, 'role': users[username]['role']}), 200


@app.route('/api/register', methods=['POST'])
@admin_required
def register(current_user):
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    role = data.get('role', 'user')

    if not username or not password:
        return jsonify({'message': 'Username and password required'}), 400

    users = load_users()
    if username in users:
        return jsonify({'message': 'User already exists'}), 400

    users[username] = {
        'password': generate_password_hash(password),
        'role': role,
        'created_at': datetime.now().isoformat()
    }
    save_users(users)
    return jsonify({'message': 'User registered successfully'}), 201


@app.route('/api/upload', methods=['POST'])
@token_required
def upload_pdf(current_user):
    if 'files' not in request.files:
        return jsonify({'message': 'No files provided'}), 400

    files = request.files.getlist('files')
    uploaded, errors = [], []

    for file in files:
        if not file.filename or not file.filename.lower().endswith('.pdf'):
            errors.append(f"{file.filename}: Not a PDF")
            continue
        try:
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            uploaded.append(filename)
        except Exception as e:
            errors.append(f"{file.filename}: {e}")

    stats = None
    if uploaded:
        try:
            search_system.process_pdfs()
            stats = search_system.get_statistics()
        except Exception as e:
            return jsonify({'message': 'Uploaded but processing failed', 'error': str(e)}), 500

    return jsonify({
        'message': f'Uploaded {len(uploaded)} files',
        'uploaded': uploaded,
        'errors': errors,
        'statistics': stats
    }), 200


@app.route('/api/search', methods=['POST'])
@token_required
def search(current_user):
    """
    Search endpoint with full pipeline control.

    Request body:
    {
        "query": "cancer detection",
        "top_k": 5,
        "faiss_candidates": 20,
        "use_query_expansion": true,
        "use_mmr": true,
        "use_reranking": true
    }
    """
    data = request.get_json()

    query = data.get('query', '').strip()
    if not query:
        return jsonify({'message': 'Query is required'}), 400

    top_k = data.get('top_k', 5)
    faiss_candidates = data.get('faiss_candidates', 20)
    use_query_expansion = data.get('use_query_expansion', True)
    use_mmr = data.get('use_mmr', True)
    use_reranking = data.get('use_reranking', True)

    try:
        results = search_system.search(
            query=query,
            top_k=top_k,
            faiss_candidates=faiss_candidates,
            use_query_expansion=use_query_expansion,
            use_mmr=use_mmr,
            use_reranking=use_reranking
        )

        return jsonify({
            'query': query,
            'results': results,
            'count': len(results),
            'pipeline': {
                'query_expansion': use_query_expansion,
                'mmr': use_mmr,
                'reranking': use_reranking
            }
        }), 200

    except Exception as e:
        return jsonify({'message': f'Search failed: {str(e)}'}), 500


@app.route('/api/statistics', methods=['GET'])
@token_required
def get_statistics(current_user):
    return jsonify(search_system.get_statistics()), 200


@app.route('/api/pdfs', methods=['GET'])
@token_required
def list_pdfs(current_user):
    pdfs = search_system.db.get_all_pdfs()
    return jsonify({'pdfs': pdfs, 'total': len(pdfs)}), 200


@app.route('/api/pdf/<pdf_id>', methods=['GET'])
@token_required
def get_pdf(current_user, pdf_id):
    pdf = search_system.db.get_pdf_by_id(pdf_id)
    if not pdf:
        return jsonify({'message': 'PDF not found'}), 404
    chunks = search_system.db.get_chunks_by_pdf_id(pdf_id)
    return jsonify({'pdf': pdf, 'chunks': chunks}), 200


@app.route('/api/verify', methods=['GET'])
@admin_required
def verify_integrity(current_user):
    verification = search_system.verify_index_integrity()
    return jsonify({
        'verification': verification,
        'status': 'OK' if verification['in_sync'] else 'OUT_OF_SYNC'
    }), 200


@app.route('/api/rebuild', methods=['POST'])
@admin_required
def rebuild_index(current_user):
    try:
        search_system.index = search_system._rebuild_faiss_from_db()
        return jsonify({
            'message': 'FAISS index rebuilt',
            'statistics': search_system.get_statistics()
        }), 200
    except Exception as e:
        return jsonify({'message': f'Rebuild failed: {str(e)}'}), 500


@app.route('/api/reprocess', methods=['POST'])
@admin_required
def reprocess(current_user):
    try:
        search_system.process_pdfs(force_reprocess=True)
        return jsonify({
            'message': 'All PDFs reprocessed',
            'statistics': search_system.get_statistics()
        }), 200
    except Exception as e:
        return jsonify({'message': f'Reprocessing failed: {str(e)}'}), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()}), 200


@app.errorhandler(413)
def too_large(e):
    return jsonify({'message': 'File too large (max 50MB)'}), 413


if __name__ == '__main__':
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    print("\n" + "="*60)
    print("PDF Semantic Search API v3")
    print("Query Expansion + MMR + Reranking")
    print("="*60)
    print("Credentials → admin / admin123")
    print("\nKey Endpoints:")
    print("  POST /api/search - Search with pipeline controls")
    print("  POST /api/upload - Upload PDFs")
    print("  GET  /api/statistics - Stats")
    print("  GET  /api/pdfs - List PDFs")
    print("  GET  /api/verify - Check index integrity (admin)")
    print("  POST /api/rebuild - Rebuild FAISS (admin)")
    print("  POST /api/reprocess - Reprocess all PDFs (admin)")
    print("="*60 + "\n")

    app.run(debug=True, host='0.0.0.0', port=5000)