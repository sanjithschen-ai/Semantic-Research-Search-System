"""
Client v3 for PDF Semantic Search API
Supports toggling query expansion, MMR, and reranking per search
"""

import requests
import os
from typing import List, Optional


class PDFSearchClient:
    """Client for PDF Semantic Search API v3"""

    def __init__(self, base_url: str = "http://localhost:5000"):
        self.base_url = base_url
        self.token = None
        self.username = None

    def login(self, username: str, password: str) -> bool:
        try:
            response = requests.post(
                f"{self.base_url}/api/login",
                json={"username": username, "password": password}
            )
            if response.status_code == 200:
                result = response.json()
                self.token = result['token']
                self.username = result['username']
                print(f"✓ Logged in as {self.username}")
                return True
            print(f"✗ Login failed: {response.json().get('message')}")
            return False
        except Exception as e:
            print(f"✗ Login error: {e}")
            return False

    def _headers(self) -> dict:
        if not self.token:
            raise Exception("Not logged in")
        return {"Authorization": f"Bearer {self.token}"}

    def upload_pdfs(self, pdf_paths: List[str]) -> dict:
        files = []
        for path in pdf_paths:
            path = path.strip()
            if not os.path.exists(path):
                print(f"  ✗ Not found: {path}")
                continue
            if not path.lower().endswith('.pdf'):
                print(f"  ✗ Not a PDF: {path}")
                continue
            files.append(('files', open(path, 'rb')))

        if not files:
            print("No valid PDF files to upload")
            return {}

        try:
            response = requests.post(
                f"{self.base_url}/api/upload",
                files=files,
                headers=self._headers()
            )
            for _, f in files:
                f.close()

            result = response.json()
            if response.status_code == 200:
                print(f"✓ {result['message']}")
                if result.get('uploaded'):
                    print(f"  Files: {', '.join(result['uploaded'])}")
                if result.get('statistics'):
                    s = result['statistics']
                    print(f"  Total PDFs: {s['total_pdfs']} | Chunks: {s['total_chunks']}")
                if result.get('errors'):
                    print(f"  Errors: {result['errors']}")
            else:
                print(f"✗ {result.get('message')}")
            return result
        except Exception as e:
            print(f"✗ Upload error: {e}")
            return {}

    def search(
        self,
        query: str,
        top_k: int = 5,
        faiss_candidates: int = 20,
        use_query_expansion: bool = True,
        use_mmr: bool = True,
        use_reranking: bool = True
    ) -> List[dict]:
        try:
            response = requests.post(
                f"{self.base_url}/api/search",
                json={
                    "query": query,
                    "top_k": top_k,
                    "faiss_candidates": faiss_candidates,
                    "use_query_expansion": use_query_expansion,
                    "use_mmr": use_mmr,
                    "use_reranking": use_reranking
                },
                headers=self._headers()
            )
            if response.status_code == 200:
                return response.json().get('results', [])
            print(f"✗ Search failed: {response.json().get('message')}")
            return []
        except Exception as e:
            print(f"✗ Search error: {e}")
            return []

    def get_statistics(self) -> dict:
        try:
            response = requests.get(f"{self.base_url}/api/statistics", headers=self._headers())
            return response.json() if response.status_code == 200 else {}
        except Exception as e:
            print(f"✗ Error: {e}")
            return {}

    def list_pdfs(self) -> List[dict]:
        try:
            response = requests.get(f"{self.base_url}/api/pdfs", headers=self._headers())
            return response.json().get('pdfs', []) if response.status_code == 200 else []
        except Exception as e:
            print(f"✗ Error: {e}")
            return []

    def verify_integrity(self) -> Optional[dict]:
        try:
            response = requests.get(f"{self.base_url}/api/verify", headers=self._headers())
            return response.json() if response.status_code == 200 else None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None

    def rebuild_index(self) -> bool:
        try:
            response = requests.post(f"{self.base_url}/api/rebuild", headers=self._headers())
            result = response.json()
            if response.status_code == 200:
                print(f"✓ {result['message']}")
                s = result.get('statistics', {})
                print(f"  PDFs: {s.get('total_pdfs')} | Chunks: {s.get('total_chunks')} | Vectors: {s.get('faiss_vectors')}")
                return True
            print(f"✗ {result.get('message')}")
            return False
        except Exception as e:
            print(f"✗ Error: {e}")
            return False

    def reprocess_all(self) -> bool:
        try:
            response = requests.post(f"{self.base_url}/api/reprocess", headers=self._headers())
            result = response.json()
            if response.status_code == 200:
                print(f"✓ {result['message']}")
                s = result.get('statistics', {})
                print(f"  PDFs: {s.get('total_pdfs')} | Chunks: {s.get('total_chunks')}")
                return True
            print(f"✗ {result.get('message')}")
            return False
        except Exception as e:
            print(f"✗ Error: {e}")
            return False


def ask_toggle(label: str, default: bool = True) -> bool:
    """Ask user to toggle a feature on/off"""
    default_str = "Y/n" if default else "y/N"
    choice = input(f"  {label}? [{default_str}]: ").strip().lower()
    if choice == '':
        return default
    return choice == 'y'


def main():
    client = PDFSearchClient()

    print("\n" + "="*60)
    print("PDF Semantic Search Client v3")
    print("Query Expansion + MMR + Reranking")
    print("="*60)

    username = input("\nUsername [admin]: ").strip() or "admin"
    password = input("Password [admin123]: ").strip() or "admin123"

    if not client.login(username, password):
        print("Login failed.")
        return

    while True:
        print("\n" + "="*60)
        print("Menu:")
        print("  1. Upload PDFs")
        print("  2. Search")
        print("  3. List PDFs")
        print("  4. View statistics")
        print("  5. Verify integrity (admin)")
        print("  6. Rebuild FAISS index (admin)")
        print("  7. Reprocess all PDFs (admin)")
        print("  8. Exit")
        print("="*60)

        choice = input("\nSelect option (1-8): ").strip()

        if choice == '1':
            paths = input("\nEnter PDF file paths (comma-separated):\n> ").strip()
            if paths:
                client.upload_pdfs([p.strip() for p in paths.split(',')])

        elif choice == '2':
            query = input("\nEnter search query: ").strip()
            if not query:
                continue

            top_k_str = input("Number of results [5]: ").strip() or "5"
            top_k = int(top_k_str) if top_k_str.isdigit() else 5

            candidates_str = input("FAISS candidates to fetch [20]: ").strip() or "20"
            faiss_candidates = int(candidates_str) if candidates_str.isdigit() else 20

            print("\nPipeline settings:")
            use_qe = ask_toggle("Query Expansion", default=True)
            use_mmr = ask_toggle("MMR (diversity)", default=True)
            use_rr = ask_toggle("Reranking", default=True)

            print(f"\nSearching for: '{query}'...")
            results = client.search(
                query=query,
                top_k=top_k,
                faiss_candidates=faiss_candidates,
                use_query_expansion=use_qe,
                use_mmr=use_mmr,
                use_reranking=use_rr
            )

            if results:
                print(f"\nFound {len(results)} results:\n")
                for i, r in enumerate(results, 1):
                    print(f"{'─'*50}")
                    print(f"Result {i}")
                    print(f"  File      : {r['filename']}")
                    print(f"  Chunk ID  : {r['chunk_id'][:8]}...")
                    print(f"  Similarity: {r['similarity_score']:.4f}")
                    if r.get('rerank_score') is not None:
                        print(f"  Rerank    : {r['rerank_score']:.4f}")
                    print(f"  Text      : {r['text'][:300]}...")
                print()
            else:
                print("No results found.")

        elif choice == '3':
            pdfs = client.list_pdfs()
            if pdfs:
                print(f"\nTotal PDFs: {len(pdfs)}\n")
                for pdf in pdfs:
                    print(f"  • {pdf['filename']}")
                    print(f"    ID: {pdf['pdf_id'][:8]}... | Chunks: {pdf['total_chunks']} | Words: {pdf['total_words']}")
            else:
                print("No PDFs in the system.")

        elif choice == '4':
            stats = client.get_statistics()
            if stats:
                print("\nSystem Statistics:")
                print(f"  Total PDFs       : {stats.get('total_pdfs')}")
                print(f"  Total Chunks     : {stats.get('total_chunks')}")
                print(f"  Total Words      : {stats.get('total_words')}")
                print(f"  FAISS Vectors    : {stats.get('faiss_vectors')}")
                print(f"  Embedding Dim    : {stats.get('embedding_dimension')}")

        elif choice == '5':
            result = client.verify_integrity()
            if result:
                v = result['verification']
                print(f"\n  DB Chunks    : {v['db_chunks']}")
                print(f"  FAISS Vectors: {v['faiss_vectors']}")
                print(f"  Mapping Size : {v['mapping_size']}")
                print(f"  Status       : {result['status']}")
                if not v['in_sync']:
                    if input("\n  Out of sync! Rebuild now? (y/n): ").strip().lower() == 'y':
                        client.rebuild_index()

        elif choice == '6':
            if input("\nRebuild FAISS from database? (y/n): ").strip().lower() == 'y':
                client.rebuild_index()

        elif choice == '7':
            if input("\nReprocess all PDFs? This may take time. (y/n): ").strip().lower() == 'y':
                client.reprocess_all()

        elif choice == '8':
            print("\nGoodbye!")
            break

        else:
            print("\nInvalid option.")


if __name__ == "__main__":
    main()