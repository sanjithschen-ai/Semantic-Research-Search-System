"""
PDF Semantic Search v3
Upgrades over v2:
  - Query Expansion  : Enriches query with synonyms/related terms before searching
  - MMR              : Removes redundant results, maximizes diversity
  - Reranking        : Cross-encoder model rescores top candidates for accuracy
"""

import hashlib
import numpy as np
import faiss
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from sentence_transformers import SentenceTransformer, CrossEncoder
import nltk
from nltk.tokenize import sent_tokenize
from nltk.corpus import wordnet
import PyPDF2

from db import Database

# Download required NLTK data
for resource in ['punkt', 'wordnet', 'omw-1.4']:
    try:
        nltk.data.find(f'tokenizers/{resource}' if resource == 'punkt' else f'corpora/{resource}')
    except LookupError:
        nltk.download(resource, quiet=True)


class PDFSemanticSearch:
    """
    PDF Semantic Search with:
      - SQLite + FAISS IndexIDMap (v2 base)
      - Query Expansion
      - MMR (Maximal Marginal Relevance)
      - Cross-Encoder Reranking
    """

    def __init__(
            self,
            pdf_directory: str = "pdf_library",
            data_directory: str = "search_data",
            model_name: str = "all-MiniLM-L6-v2",
            reranker_model: str = "cross-encoder/ms-marco-MiniLM-L-6-v2",
            chunk_size: int = 512,
            overlap: int = 50,
            mmr_lambda: float = 0.7,
            query_expansion_terms: int = 3
    ):
        """
        Args:
            pdf_directory         : Folder containing PDFs
            data_directory        : Folder for DB and FAISS index
            model_name            : Bi-encoder for embeddings
            reranker_model        : Cross-encoder for reranking
            chunk_size            : Max tokens per chunk
            overlap               : Overlap sentences between chunks
            mmr_lambda            : MMR tradeoff. 1.0 = pure relevance, 0.0 = pure diversity
            query_expansion_terms : Synonyms to add per query word
        """
        self.pdf_directory = Path(pdf_directory)
        self.data_directory = Path(data_directory)
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.mmr_lambda = mmr_lambda
        self.query_expansion_terms = query_expansion_terms

        # Create directories
        self.pdf_directory.mkdir(exist_ok=True)
        self.data_directory.mkdir(exist_ok=True)

        # Database
        self.db = Database(str(self.data_directory / "pdf_search.db"))

        # FAISS index path
        self.faiss_index_file = self.data_directory / "faiss_idmap.index"

        # Bi-encoder: fast embedding for retrieval
        print(f"Loading bi-encoder: {model_name}")
        self.model = SentenceTransformer(model_name)
        self.embedding_dim = self.model.get_sentence_embedding_dimension()

        # Cross-encoder: slower but accurate reranker
        print(f"Loading cross-encoder (reranker): {reranker_model}")
        self.reranker = CrossEncoder(reranker_model)

        # Load or create FAISS index
        self.index = self._load_or_create_faiss_index()

    # ─────────────────────────────────────────────
    # FAISS Index Management
    # ─────────────────────────────────────────────

    def _load_or_create_faiss_index(self) -> faiss.IndexIDMap:
        """Load existing index or rebuild from DB"""
        self._chunk_id_mapping: Dict[int, str] = {}

        if self.faiss_index_file.exists():
            try:
                print(f"Loading FAISS index...")
                index = faiss.read_index(str(self.faiss_index_file))
                print(f"Loaded {index.ntotal} vectors")

                # Rebuild int→UUID mapping from DB
                chunks = self.db.get_all_chunks()
                for i, chunk in enumerate(chunks):
                    self._chunk_id_mapping[i] = chunk['chunk_id']

                return index
            except Exception as e:
                print(f"Failed to load FAISS: {e} — rebuilding...")
                return self._rebuild_faiss_from_db()
        else:
            print("Creating new FAISS IndexIDMap")
            return self._create_new_index()

    def _create_new_index(self) -> faiss.IndexIDMap:
        """Create empty FAISS IndexIDMap"""
        base = faiss.IndexFlatL2(self.embedding_dim)
        return faiss.IndexIDMap(base)

    def _rebuild_faiss_from_db(self) -> faiss.IndexIDMap:
        """Rebuild FAISS index from SQLite (crash recovery)"""
        print("Rebuilding FAISS from database...")
        index = self._create_new_index()
        chunks = self.db.get_all_chunks()

        if not chunks:
            print("No chunks found in database")
            return index

        texts = [c['text'] for c in chunks]
        embeddings = self.model.encode(texts, show_progress_bar=True, batch_size=32)

        self._chunk_id_mapping = {i: c['chunk_id'] for i, c in enumerate(chunks)}
        int_ids = np.array(list(self._chunk_id_mapping.keys()), dtype=np.int64)

        index.add_with_ids(embeddings.astype('float32'), int_ids)
        self._save_faiss_index(index)

        print(f"Rebuilt index with {index.ntotal} vectors")
        return index

    def _save_faiss_index(self, index: Optional[faiss.IndexIDMap] = None):
        """Save FAISS index to disk"""
        faiss.write_index(index or self.index, str(self.faiss_index_file))

    def _ensure_mapping_loaded(self):
        """Lazily load chunk ID mapping if missing"""
        if not getattr(self, '_chunk_id_mapping', None):
            chunks = self.db.get_all_chunks()
            self._chunk_id_mapping = {i: c['chunk_id'] for i, c in enumerate(chunks)}

    # ─────────────────────────────────────────────
    # PDF Processing
    # ─────────────────────────────────────────────

    def _compute_file_hash(self, file_path: Path) -> str:
        """SHA256 hash for change detection"""
        h = hashlib.sha256()
        with open(file_path, "rb") as f:
            for block in iter(lambda: f.read(4096), b""):
                h.update(block)
        return h.hexdigest()

    def extract_text_from_pdf(self, pdf_path: Path) -> str:
        """Extract raw text from PDF"""
        text = ""
        try:
            with open(pdf_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += f"\n{page_text}"
        except Exception as e:
            print(f"Error reading {pdf_path.name}: {e}")
        return text.strip()

    def semantic_chunking(self, text: str) -> List[Dict]:
        """Split text into overlapping semantic chunks"""
        sentences = sent_tokenize(text)
        chunks = []
        current, current_len = [], 0

        for sentence in sentences:
            sentence_len = len(sentence.split())

            if current_len + sentence_len > self.chunk_size and current:
                chunk_text = " ".join(current)
                chunks.append({
                    "text": chunk_text,
                    "char_count": len(chunk_text),
                    "word_count": len(chunk_text.split())
                })
                # Keep last 2 sentences as overlap
                current = current[-min(2, len(current)):] + [sentence]
                current_len = sum(len(s.split()) for s in current)
            else:
                current.append(sentence)
                current_len += sentence_len

        if current:
            chunk_text = " ".join(current)
            chunks.append({
                "text": chunk_text,
                "char_count": len(chunk_text),
                "word_count": len(chunk_text.split())
            })

        return chunks

    def process_pdfs(self, force_reprocess: bool = False):
        """Process all PDFs with incremental update support"""
        pdf_files = list(self.pdf_directory.glob("*.pdf"))
        if not pdf_files:
            print(f"No PDFs found in {self.pdf_directory}")
            return

        print(f"Found {len(pdf_files)} PDFs")
        self._ensure_mapping_loaded()
        new_chunks_count = 0

        for pdf_path in pdf_files:
            filename = pdf_path.name
            current_hash = self._compute_file_hash(pdf_path)
            pdf_record = self.db.get_pdf_by_filename(filename)

            if pdf_record and not force_reprocess:
                if pdf_record['file_hash'] == current_hash:
                    print(f"Skipping {filename} (unchanged)")
                    continue
                else:
                    print(f"Reprocessing {filename} (changed)")
                    self._remove_pdf_from_index(pdf_record['pdf_id'])
                    self.db.delete_chunks_by_pdf_id(pdf_record['pdf_id'])
                    pdf_id = pdf_record['pdf_id']
                    self.db.update_pdf_hash(pdf_id, current_hash)
            else:
                print(f"Processing new: {filename}")
                if pdf_record:
                    self._remove_pdf_from_index(pdf_record['pdf_id'])
                    self.db.delete_chunks_by_pdf_id(pdf_record['pdf_id'])
                    pdf_id = pdf_record['pdf_id']
                    self.db.update_pdf_hash(pdf_id, current_hash)
                else:
                    pdf_id = self.db.add_pdf(filename, current_hash)

            text = self.extract_text_from_pdf(pdf_path)
            if not text:
                print(f"Warning: No text in {filename}")
                continue

            chunks = self.semantic_chunking(text)
            print(f"  → {len(chunks)} chunks")

            chunk_ids = self.db.add_chunks(pdf_id, chunks)
            embeddings = self.model.encode(
                [c['text'] for c in chunks],
                show_progress_bar=True,
                batch_size=32
            )

            start = len(self._chunk_id_mapping)
            for i, chunk_id in enumerate(chunk_ids):
                self._chunk_id_mapping[start + i] = chunk_id

            int_ids = np.arange(start, start + len(chunk_ids), dtype=np.int64)
            self.index.add_with_ids(embeddings.astype('float32'), int_ids)
            new_chunks_count += len(chunks)

        if new_chunks_count > 0:
            self._save_faiss_index()
            print(f"\nDone. Added {new_chunks_count} chunks | FAISS total: {self.index.ntotal}")
        else:
            print("No new PDFs processed")

    def _remove_pdf_from_index(self, pdf_id: str):
        """Remove a PDF's vectors from FAISS before reprocessing"""
        chunks = self.db.get_chunks_by_pdf_id(pdf_id)
        chunk_ids_to_remove = {c['chunk_id'] for c in chunks}
        ids_to_remove = [
            int_id for int_id, cid in self._chunk_id_mapping.items()
            if cid in chunk_ids_to_remove
        ]
        if ids_to_remove:
            self._rebuild_index_without_ids(ids_to_remove)

    def _rebuild_index_without_ids(self, ids_to_remove: List[int]):
        """Rebuild FAISS excluding specific integer IDs"""
        remove_set = set(ids_to_remove)
        remaining = [
            cid for int_id, cid in self._chunk_id_mapping.items()
            if int_id not in remove_set
        ]

        if not remaining:
            self.index = self._create_new_index()
            self._chunk_id_mapping = {}
            return

        chunks = self.db.get_chunks_by_ids(remaining)
        embeddings = self.model.encode([c['text'] for c in chunks], batch_size=32)

        new_index = self._create_new_index()
        new_mapping = {i: c['chunk_id'] for i, c in enumerate(chunks)}
        int_ids = np.array(list(new_mapping.keys()), dtype=np.int64)
        new_index.add_with_ids(embeddings.astype('float32'), int_ids)

        self.index = new_index
        self._chunk_id_mapping = new_mapping

    # ─────────────────────────────────────────────
    # Feature 1: Query Expansion
    # ─────────────────────────────────────────────

    def expand_query(self, query: str) -> str:
        """
        Expand query with WordNet synonyms.

        Example:
          Input : "cancer detection"
          Output: "cancer detection tumor neoplasm identification diagnosis"

        Why:
          Embedding models may miss relevant chunks if exact terms differ.
          Synonyms bridge the vocabulary gap.
        """
        words = query.lower().split()
        expanded_terms = list(words)  # Start with original words

        for word in words:
            synonyms = set()

            for synset in wordnet.synsets(word):
                for lemma in synset.lemmas():
                    synonym = lemma.name().replace('_', ' ')
                    # Only add if different from original and not multi-word
                    if synonym != word and len(synonym.split()) == 1:
                        synonyms.add(synonym)

                    if len(synonyms) >= self.query_expansion_terms:
                        break

                if len(synonyms) >= self.query_expansion_terms:
                    break

            expanded_terms.extend(list(synonyms)[:self.query_expansion_terms])

        expanded_query = " ".join(expanded_terms)
        print(f"  Query expanded: '{query}' → '{expanded_query}'")
        return expanded_query

    # ─────────────────────────────────────────────
    # Feature 2: MMR (Maximal Marginal Relevance)
    # ─────────────────────────────────────────────

    def apply_mmr(
            self,
            query_embedding: np.ndarray,
            candidate_embeddings: np.ndarray,
            candidates: List[Dict],
            top_k: int
    ) -> List[Dict]:
        """
        MMR selects results that are:
          - Relevant to the query
          - Different from already selected results

        Formula:
          MMR = argmax [ λ * sim(query, doc) - (1-λ) * max sim(doc, selected) ]

        Args:
            query_embedding      : 1D embedding of the query
            candidate_embeddings : 2D array of candidate chunk embeddings
            candidates           : Candidate result dicts from FAISS
            top_k                : Final number of results to return

        Returns:
            Diverse, relevant subset of candidates

        λ (mmr_lambda) controls the tradeoff:
            λ = 1.0 → pure relevance (like normal search)
            λ = 0.5 → balanced relevance and diversity
            λ = 0.0 → pure diversity
        """
        if len(candidates) <= top_k:
            return candidates

        # Normalize embeddings for cosine similarity
        def normalize(v: np.ndarray) -> np.ndarray:
            norms = np.linalg.norm(v, axis=-1, keepdims=True)
            return v / (norms + 1e-10)

        query_emb = normalize(query_embedding.reshape(1, -1))
        candidate_embs = normalize(candidate_embeddings)

        # Relevance scores: cosine similarity between query and each candidate
        relevance_scores = (candidate_embs @ query_emb.T).flatten()

        selected_indices = []  # Indices of chosen candidates
        selected_embeddings = []  # Embeddings of chosen candidates
        remaining_indices = list(range(len(candidates)))

        for _ in range(min(top_k, len(candidates))):
            if not selected_embeddings:
                # First pick: just take the most relevant
                best_idx = int(np.argmax(relevance_scores))
            else:
                # Compute similarity between remaining and all selected
                selected_embs = np.vstack(selected_embeddings)
                similarity_to_selected = (candidate_embs[remaining_indices] @ selected_embs.T)
                max_sim_to_selected = similarity_to_selected.max(axis=1)

                # MMR score for each remaining candidate
                mmr_scores = (
                        self.mmr_lambda * relevance_scores[remaining_indices]
                        - (1 - self.mmr_lambda) * max_sim_to_selected
                )
                best_idx = remaining_indices[int(np.argmax(mmr_scores))]

            selected_indices.append(best_idx)
            selected_embeddings.append(candidate_embs[best_idx])
            remaining_indices = [i for i in remaining_indices if i != best_idx]

        print(f"  MMR: {len(candidates)} candidates → {len(selected_indices)} diverse results")
        return [candidates[i] for i in selected_indices]

    # ─────────────────────────────────────────────
    # Feature 3: Cross-Encoder Reranking
    # ─────────────────────────────────────────────

    def rerank(self, query: str, candidates: List[Dict]) -> List[Dict]:
        """
        Rerank candidates using a cross-encoder model.

        Why:
          FAISS bi-encoder is fast but approximate.
          Cross-encoder reads (query + chunk) together for accurate scoring.
          This is slower but much more accurate for final ranking.

        Flow:
          FAISS returns top 20 → cross-encoder rescores → return top 5

        Args:
            query      : Original user query
            candidates : List of results from FAISS/MMR

        Returns:
            Same candidates, sorted by cross-encoder score
        """
        if not candidates:
            return []

        # Create (query, chunk_text) pairs for cross-encoder
        pairs = [(query, c['text']) for c in candidates]

        # Cross-encoder scores each pair
        scores = self.reranker.predict(pairs)

        # Attach scores and sort descending
        for i, candidate in enumerate(candidates):
            candidate['rerank_score'] = float(scores[i])

        reranked = sorted(candidates, key=lambda x: x['rerank_score'], reverse=True)
        print(f"  Reranked {len(reranked)} results by cross-encoder")
        return reranked

    # ─────────────────────────────────────────────
    # Main Search Pipeline
    # ─────────────────────────────────────────────

    def search(
            self,
            query: str,
            top_k: int = 5,
            faiss_candidates: int = 20,
            use_query_expansion: bool = True,
            use_mmr: bool = True,
            use_reranking: bool = True
    ) -> List[Dict]:
        """
        Full search pipeline:
          1. Query Expansion  → enrich query with synonyms
          2. FAISS Search     → fast vector retrieval (top 20)
          3. MMR              → remove redundant results
          4. Reranking        → cross-encoder rescores for accuracy
          5. Return top_k

        Args:
            query              : User search query
            top_k              : Final number of results to return
            faiss_candidates   : How many candidates to fetch from FAISS before MMR/reranking
            use_query_expansion: Toggle query expansion
            use_mmr            : Toggle MMR diversity
            use_reranking      : Toggle cross-encoder reranking

        Returns:
            List of results sorted by relevance
        """
        self._ensure_mapping_loaded()

        stats = self.db.get_statistics()
        if stats['total_chunks'] == 0:
            print("No documents in database")
            return []

        print(f"\nSearching: '{query}'")

        # ── Step 1: Query Expansion ──────────────────
        if use_query_expansion:
            search_query = self.expand_query(query)
        else:
            search_query = query

        # ── Step 2: FAISS Vector Search ──────────────
        query_embedding = self.model.encode([search_query]).astype('float32')
        k = min(faiss_candidates, self.index.ntotal)
        distances, int_ids = self.index.search(query_embedding, k)

        # Map FAISS int IDs → chunk UUIDs
        chunk_ids = [
            self._chunk_id_mapping.get(int(iid))
            for iid in int_ids[0]
            if self._chunk_id_mapping.get(int(iid))
        ]

        if not chunk_ids:
            print("No results found in FAISS")
            return []

        # Fetch chunk data from SQLite
        candidates = []
        for i, chunk_id in enumerate(chunk_ids):
            chunk = self.db.get_chunk_by_id(chunk_id)
            if not chunk:
                continue
            pdf = self.db.get_pdf_by_id(chunk['pdf_id'])
            distance = float(distances[0][i])
            candidates.append({
                'chunk_id': chunk['chunk_id'],
                'pdf_id': chunk['pdf_id'],
                'filename': pdf['filename'] if pdf else 'Unknown',
                'text': chunk['text'],
                'word_count': chunk['word_count'],
                'similarity_score': round(1 / (1 + distance), 4),
                'distance': distance,
                'rerank_score': None
            })

        print(f"  FAISS returned {len(candidates)} candidates")

        # ── Step 3: MMR ──────────────────────────────
        if use_mmr and len(candidates) > top_k:
            # Get embeddings for all candidates
            candidate_texts = [c['text'] for c in candidates]
            candidate_embeddings = self.model.encode(candidate_texts).astype('float32')
            candidates = self.apply_mmr(
                query_embedding=query_embedding[0],
                candidate_embeddings=candidate_embeddings,
                candidates=candidates,
                top_k=min(faiss_candidates, len(candidates))
            )

        # ── Step 4: Reranking ────────────────────────
        if use_reranking:
            # Use original query (not expanded) for reranking accuracy
            candidates = self.rerank(query, candidates)

        # ── Step 5: Return top_k ─────────────────────
        final_results = candidates[:top_k]
        print(f"  Returning top {len(final_results)} results\n")
        return final_results

    # ─────────────────────────────────────────────
    # Utilities
    # ─────────────────────────────────────────────

    def get_statistics(self) -> Dict:
        """Get database and FAISS statistics"""
        db_stats = self.db.get_statistics()
        return {
            'total_pdfs': db_stats['total_pdfs'],
            'total_chunks': db_stats['total_chunks'],
            'total_words': db_stats['total_words'],
            'faiss_vectors': self.index.ntotal,
            'embedding_dimension': self.embedding_dim
        }

    def verify_index_integrity(self) -> Dict:
        """Verify FAISS and SQLite are in sync"""
        db_stats = self.db.get_statistics()
        faiss_count = self.index.ntotal
        return {
            'db_chunks': db_stats['total_chunks'],
            'faiss_vectors': faiss_count,
            'mapping_size': len(self._chunk_id_mapping),
            'in_sync': db_stats['total_chunks'] == faiss_count
        }