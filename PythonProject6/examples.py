"""
Example Usage and Testing for PDF Semantic Search v2
Demonstrates SQLite + FAISS IndexIDMap architecture
"""

from pdf_semantic_search_v2 import PDFSemanticSearch
from db import Database


def example_1_basic_usage():
    """Basic usage example"""
    print("\n" + "=" * 70)
    print("EXAMPLE 1: Basic Usage")
    print("=" * 70)

    # Initialize
    search = PDFSemanticSearch(
        pdf_directory="pdf_library",
        data_directory="search_data"
    )

    # Process PDFs
    print("\n1. Processing PDFs...")
    search.process_pdfs()

    # Get statistics
    print("\n2. Statistics:")
    stats = search.get_statistics()
    for key, value in stats.items():
        print(f"   {key}: {value}")

    # Search
    if stats['total_chunks'] > 0:
        print("\n3. Search Example:")
        results = search.search("machine learning", top_k=3)

        for i, result in enumerate(results, 1):
            print(f"\n   Result {i}:")
            print(f"   Chunk ID: {result['chunk_id']}")
            print(f"   PDF ID: {result['pdf_id']}")
            print(f"   Filename: {result['filename']}")
            print(f"   Score: {result['similarity_score']:.4f}")
            print(f"   Text: {result['text'][:150]}...")


def example_2_database_operations():
    """Database operations example"""
    print("\n" + "=" * 70)
    print("EXAMPLE 2: Database Operations")
    print("=" * 70)

    db = Database("search_data/pdf_search.db")

    # Get all PDFs
    print("\n1. All PDFs:")
    pdfs = db.get_all_pdfs()
    for pdf in pdfs:
        print(f"   - {pdf['filename']} (ID: {pdf['pdf_id'][:8]}...)")
        print(f"     Chunks: {pdf['total_chunks']}, Words: {pdf['total_words']}")

    # Get chunks for first PDF
    if pdfs:
        print(f"\n2. Chunks for {pdfs[0]['filename']}:")
        chunks = db.get_chunks_by_pdf_id(pdfs[0]['pdf_id'])
        print(f"   Total chunks: {len(chunks)}")
        if chunks:
            print(f"   First chunk (ID: {chunks[0]['chunk_id'][:8]}...):")
            print(f"   {chunks[0]['text'][:200]}...")


def example_3_search_flow():
    """
    Demonstrate complete search flow:
    1. Query embedding
    2. FAISS search
    3. SQLite lookup
    """
    print("\n" + "=" * 70)
    print("EXAMPLE 3: Search Flow")
    print("=" * 70)

    search = PDFSemanticSearch()

    query = "artificial intelligence"
    print(f"\nQuery: '{query}'")

    # Step 1: Generate embedding
    print("\n1. Generating query embedding...")
    query_embedding = search.model.encode([query])
    print(f"   Embedding shape: {query_embedding.shape}")
    print(f"   Embedding dimension: {search.embedding_dim}")

    # Step 2: FAISS search
    print("\n2. Searching FAISS index...")
    distances, int_ids = search.index.search(query_embedding.astype('float32'), 5)
    print(f"   Found {len(int_ids[0])} results")
    print(f"   Integer IDs: {int_ids[0]}")
    print(f"   Distances: {distances[0]}")

    # Step 3: Map to chunk UUIDs
    print("\n3. Mapping to chunk UUIDs...")
    chunk_ids = [search._chunk_id_mapping.get(int(iid)) for iid in int_ids[0]]
    print(f"   Chunk UUIDs: {[cid[:8] + '...' if cid else None for cid in chunk_ids]}")

    # Step 4: SQLite lookup
    print("\n4. Looking up in SQLite...")
    for i, chunk_id in enumerate(chunk_ids):
        if chunk_id:
            chunk = search.db.get_chunk_by_id(chunk_id)
            pdf = search.db.get_pdf_by_id(chunk['pdf_id'])
            print(f"\n   Result {i + 1}:")
            print(f"   File: {pdf['filename']}")
            print(f"   Text: {chunk['text'][:100]}...")


def example_4_crash_recovery():
    """Demonstrate crash recovery"""
    print("\n" + "=" * 70)
    print("EXAMPLE 4: Crash Recovery Test")
    print("=" * 70)

    import os
    from pathlib import Path

    # Simulate crash by deleting FAISS index
    faiss_path = Path("search_data/faiss_idmap.index")

    print("\n1. Current state:")
    search = PDFSemanticSearch()
    stats_before = search.get_statistics()
    print(f"   FAISS vectors: {stats_before['faiss_vectors']}")
    print(f"   DB chunks: {stats_before['total_chunks']}")

    if faiss_path.exists():
        print("\n2. Simulating crash (deleting FAISS index)...")
        os.remove(faiss_path)
        print("   FAISS index deleted")

    print("\n3. Reinitializing (should rebuild from database)...")
    search_recovered = PDFSemanticSearch()

    print("\n4. After recovery:")
    stats_after = search_recovered.get_statistics()
    print(f"   FAISS vectors: {stats_after['faiss_vectors']}")
    print(f"   DB chunks: {stats_after['total_chunks']}")

    if stats_before['faiss_vectors'] == stats_after['faiss_vectors']:
        print("\n   ✓ Recovery successful!")
    else:
        print("\n   ✗ Recovery failed - mismatch in vector count")


def example_5_verify_integrity():
    """Verify FAISS and SQLite are in sync"""
    print("\n" + "=" * 70)
    print("EXAMPLE 5: Verify Index Integrity")
    print("=" * 70)

    search = PDFSemanticSearch()

    verification = search.verify_index_integrity()

    print("\nVerification Results:")
    print(f"   Database chunks: {verification['db_chunks']}")
    print(f"   FAISS vectors: {verification['faiss_vectors']}")
    print(f"   Mapping size: {verification['mapping_size']}")
    print(f"   In sync: {verification['in_sync']}")

    if verification['in_sync']:
        print("\n   ✓ System is synchronized")
    else:
        print("\n   ✗ System is out of sync - rebuild recommended")


def example_6_incremental_updates():
    """Test incremental updates"""
    print("\n" + "=" * 70)
    print("EXAMPLE 6: Incremental Updates")
    print("=" * 70)

    search = PDFSemanticSearch()

    print("\n1. First processing...")
    search.process_pdfs()
    stats1 = search.get_statistics()
    print(f"   Chunks: {stats1['total_chunks']}")
    print(f"   FAISS vectors: {stats1['faiss_vectors']}")

    print("\n2. Second processing (should skip unchanged)...")
    search.process_pdfs()
    stats2 = search.get_statistics()
    print(f"   Chunks: {stats2['total_chunks']}")
    print(f"   FAISS vectors: {stats2['faiss_vectors']}")

    if stats1['total_chunks'] == stats2['total_chunks']:
        print("\n   ✓ No duplicates - incremental update working")
    else:
        print("\n   ✗ Duplicate processing detected")


def example_7_uuid_demonstration():
    """Show UUID-based architecture"""
    print("\n" + "=" * 70)
    print("EXAMPLE 7: UUID Architecture")
    print("=" * 70)

    db = Database("search_data/pdf_search.db")

    pdfs = db.get_all_pdfs()

    if pdfs:
        pdf = pdfs[0]
        print(f"\nPDF: {pdf['filename']}")
        print(f"PDF ID (UUID): {pdf['pdf_id']}")
        print(f"Created: {pdf['created_at']}")

        chunks = db.get_chunks_by_pdf_id(pdf['pdf_id'])

        if chunks:
            print(f"\nFirst 3 chunks:")
            for i, chunk in enumerate(chunks[:3], 1):
                print(f"\n  Chunk {i}:")
                print(f"  Chunk ID (UUID): {chunk['chunk_id']}")
                print(f"  PDF ID: {chunk['pdf_id']}")
                print(f"  Index: {chunk['chunk_index']}")
                print(f"  Words: {chunk['word_count']}")


def run_all_examples():
    """Run all examples"""
    print("\n" + "=" * 70)
    print("PDF SEMANTIC SEARCH V2 - EXAMPLES")
    print("SQLite + FAISS IndexIDMap Architecture")
    print("=" * 70)

    examples = [
        ("Basic Usage", example_1_basic_usage),
        ("Database Operations", example_2_database_operations),
        ("Search Flow", example_3_search_flow),
        ("Crash Recovery", example_4_crash_recovery),
        ("Verify Integrity", example_5_verify_integrity),
        ("Incremental Updates", example_6_incremental_updates),
        ("UUID Architecture", example_7_uuid_demonstration),
    ]

    while True:
        print("\n" + "=" * 70)
        print("Select Example:")
        for i, (name, _) in enumerate(examples, 1):
            print(f"  {i}. {name}")
        print(f"  {len(examples) + 1}. Run All")
        print("  0. Exit")
        print("=" * 70)

        choice = input("\nEnter choice: ").strip()

        if choice == '0':
            break
        elif choice == str(len(examples) + 1):
            for name, func in examples:
                func()
                input("\nPress Enter to continue...")
        elif choice.isdigit() and 1 <= int(choice) <= len(examples):
            examples[int(choice) - 1][1]()
        else:
            print("Invalid choice")

        input("\nPress Enter to continue...")


if __name__ == "__main__":
    run_all_examples()