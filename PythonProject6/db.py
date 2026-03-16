"""
Database module for PDF Semantic Search
Handles all SQLite operations with UUID-based IDs
"""

import sqlite3
import uuid
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from datetime import datetime
from contextlib import contextmanager


class Database:
    """SQLite database handler for PDF metadata and chunks"""

    def __init__(self, db_path: str = "search_data/pdf_search.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_schema(self):
        """Initialize database schema"""
        with self.get_connection() as conn:
            conn.executescript("""
                -- PDFs table
                CREATE TABLE IF NOT EXISTS pdfs (
                    pdf_id TEXT PRIMARY KEY,
                    filename TEXT NOT NULL UNIQUE,
                    file_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    total_chunks INTEGER DEFAULT 0,
                    total_words INTEGER DEFAULT 0
                );

                -- Chunks table
                CREATE TABLE IF NOT EXISTS chunks (
                    chunk_id TEXT PRIMARY KEY,
                    pdf_id TEXT NOT NULL,
                    text TEXT NOT NULL,
                    word_count INTEGER NOT NULL,
                    char_count INTEGER NOT NULL,
                    chunk_index INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (pdf_id) REFERENCES pdfs(pdf_id) ON DELETE CASCADE
                );

                -- Indexes for performance
                CREATE INDEX IF NOT EXISTS idx_chunks_pdf_id ON chunks(pdf_id);
                CREATE INDEX IF NOT EXISTS idx_chunks_chunk_index ON chunks(chunk_index);
                CREATE INDEX IF NOT EXISTS idx_pdfs_filename ON pdfs(filename);
            """)

    def add_pdf(self, filename: str, file_hash: str) -> str:
        """
        Add a new PDF record

        Returns:
            pdf_id (UUID)
        """
        pdf_id = str(uuid.uuid4())
        now = datetime.utcnow().isoformat()

        with self.get_connection() as conn:
            conn.execute("""
                INSERT INTO pdfs (pdf_id, filename, file_hash, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
            """, (pdf_id, filename, file_hash, now, now))

        return pdf_id

    def get_pdf_by_filename(self, filename: str) -> Optional[Dict]:
        """Get PDF record by filename"""
        with self.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM pdfs WHERE filename = ?",
                (filename,)
            ).fetchone()

            return dict(row) if row else None

    def get_pdf_by_id(self, pdf_id: str) -> Optional[Dict]:
        """Get PDF record by ID"""
        with self.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM pdfs WHERE pdf_id = ?",
                (pdf_id,)
            ).fetchone()

            return dict(row) if row else None

    def update_pdf_hash(self, pdf_id: str, file_hash: str):
        """Update PDF hash and timestamp"""
        now = datetime.utcnow().isoformat()

        with self.get_connection() as conn:
            conn.execute("""
                UPDATE pdfs 
                SET file_hash = ?, updated_at = ?
                WHERE pdf_id = ?
            """, (file_hash, now, pdf_id))

    def delete_pdf(self, pdf_id: str):
        """Delete PDF and all its chunks"""
        with self.get_connection() as conn:
            conn.execute("DELETE FROM pdfs WHERE pdf_id = ?", (pdf_id,))

    def add_chunks(self, pdf_id: str, chunks: List[Dict]) -> List[str]:
        """
        Add multiple chunks for a PDF

        Args:
            pdf_id: UUID of the PDF
            chunks: List of chunk dictionaries with 'text', 'word_count', 'char_count'

        Returns:
            List of chunk_ids (UUIDs)
        """
        chunk_ids = []
        now = datetime.utcnow().isoformat()

        with self.get_connection() as conn:
            for idx, chunk in enumerate(chunks):
                chunk_id = str(uuid.uuid4())
                chunk_ids.append(chunk_id)

                conn.execute("""
                    INSERT INTO chunks (
                        chunk_id, pdf_id, text, word_count, char_count, 
                        chunk_index, created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    chunk_id,
                    pdf_id,
                    chunk['text'],
                    chunk['word_count'],
                    chunk['char_count'],
                    idx,
                    now
                ))

            # Update PDF totals
            total_words = sum(c['word_count'] for c in chunks)
            conn.execute("""
                UPDATE pdfs 
                SET total_chunks = ?, total_words = ?
                WHERE pdf_id = ?
            """, (len(chunks), total_words, pdf_id))

        return chunk_ids

    def get_chunks_by_pdf_id(self, pdf_id: str) -> List[Dict]:
        """Get all chunks for a PDF"""
        with self.get_connection() as conn:
            rows = conn.execute("""
                SELECT * FROM chunks 
                WHERE pdf_id = ?
                ORDER BY chunk_index
            """, (pdf_id,)).fetchall()

            return [dict(row) for row in rows]

    def get_chunk_by_id(self, chunk_id: str) -> Optional[Dict]:
        """Get a single chunk by ID"""
        with self.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM chunks WHERE chunk_id = ?",
                (chunk_id,)
            ).fetchone()

            return dict(row) if row else None

    def get_chunks_by_ids(self, chunk_ids: List[str]) -> List[Dict]:
        """Get multiple chunks by IDs (preserves order)"""
        if not chunk_ids:
            return []

        placeholders = ','.join('?' * len(chunk_ids))

        with self.get_connection() as conn:
            rows = conn.execute(
                f"SELECT * FROM chunks WHERE chunk_id IN ({placeholders})",
                chunk_ids
            ).fetchall()

            # Preserve order of input chunk_ids
            chunk_dict = {row['chunk_id']: dict(row) for row in rows}
            return [chunk_dict[cid] for cid in chunk_ids if cid in chunk_dict]

    def get_all_chunks(self) -> List[Dict]:
        """Get all chunks from all PDFs"""
        with self.get_connection() as conn:
            rows = conn.execute("""
                SELECT c.*, p.filename
                FROM chunks c
                JOIN pdfs p ON c.pdf_id = p.pdf_id
                ORDER BY p.filename, c.chunk_index
            """).fetchall()

            return [dict(row) for row in rows]

    def get_all_pdfs(self) -> List[Dict]:
        """Get all PDF records"""
        with self.get_connection() as conn:
            rows = conn.execute("SELECT * FROM pdfs ORDER BY filename").fetchall()
            return [dict(row) for row in rows]

    def get_statistics(self) -> Dict:
        """Get database statistics"""
        with self.get_connection() as conn:
            stats = conn.execute("""
                SELECT 
                    COUNT(DISTINCT pdf_id) as total_pdfs,
                    COUNT(*) as total_chunks,
                    SUM(word_count) as total_words
                FROM chunks
            """).fetchone()

            return {
                'total_pdfs': stats['total_pdfs'] or 0,
                'total_chunks': stats['total_chunks'] or 0,
                'total_words': stats['total_words'] or 0
            }

    def delete_chunks_by_pdf_id(self, pdf_id: str):
        """Delete all chunks for a PDF"""
        with self.get_connection() as conn:
            conn.execute("DELETE FROM chunks WHERE pdf_id = ?", (pdf_id,))
            conn.execute("""
                UPDATE pdfs 
                SET total_chunks = 0, total_words = 0
                WHERE pdf_id = ?
            """, (pdf_id,))

    def clear_all_data(self):
        """Clear all data from database (for testing/reset)"""
        with self.get_connection() as conn:
            conn.execute("DELETE FROM chunks")
            conn.execute("DELETE FROM pdfs")

    def vacuum(self):
        """Optimize database (reclaim space)"""
        with self.get_connection() as conn:
            conn.execute("VACUUM")