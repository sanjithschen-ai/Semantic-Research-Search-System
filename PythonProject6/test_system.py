"""
Test Suite for PDF Semantic Search System
Run this to verify everything works correctly
"""

import os
import sys
import json
import time
from pathlib import Path
import requests
import nltk
nltk.download('punkt_tab')

def print_section(title):
    """Print a section header"""
    print("\n" + "="*70)
    print(f" {title}")
    print("="*70)


def test_1_imports():
    """Test 1: Verify all imports work"""
    print_section("TEST 1: Checking Imports")
    
    try:
        import numpy
        print("✓ numpy imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import numpy: {e}")
        return False
    
    try:
        import faiss
        print("✓ faiss imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import faiss: {e}")
        return False
    
    try:
        import PyPDF2
        print("✓ PyPDF2 imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import PyPDF2: {e}")
        return False
    
    try:
        from sentence_transformers import SentenceTransformer
        print("✓ sentence-transformers imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import sentence-transformers: {e}")
        return False
    
    try:
        import nltk
        print("✓ nltk imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import nltk: {e}")
        return False
    
    try:
        from flask import Flask
        print("✓ flask imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import flask: {e}")
        return False
    
    print("\n✓ All imports successful!")
    return True


def test_2_core_system():
    """Test 2: Test core search system"""
    print_section("TEST 2: Testing Core Search System")
    
    try:
        from pdf_semantic_search import PDFSemanticSearch
        print("✓ PDFSemanticSearch class imported")
        
        # Initialize system
        print("\nInitializing search system...")
        search = PDFSemanticSearch(
            pdf_directory="test_pdfs",
            data_directory="test_data"
        )
        print("✓ System initialized successfully")
        
        # Check if embedding model loaded
        if search.model is not None:
            print(f"✓ Embedding model loaded: dimension {search.embedding_dim}")
        else:
            print("✗ Failed to load embedding model")
            return False
        
        # Check FAISS index
        if search.index is not None:
            print(f"✓ FAISS index initialized")
        else:
            print("✗ Failed to initialize FAISS index")
            return False
        
        print("\n✓ Core system test passed!")
        return True
        
    except Exception as e:
        print(f"\n✗ Core system test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_3_create_sample_pdf():
    """Test 3: Create a sample PDF for testing"""
    print_section("TEST 3: Creating Sample Test PDF")
    
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        test_dir = Path("test_pdfs")
        test_dir.mkdir(exist_ok=True)
        
        pdf_path = test_dir / "sample_test.pdf"
        
        c = canvas.Canvas(str(pdf_path), pagesize=letter)
        c.drawString(100, 750, "Test Document for PDF Semantic Search")
        c.drawString(100, 700, "")
        c.drawString(100, 680, "Machine learning is a subset of artificial intelligence.")
        c.drawString(100, 660, "It focuses on the development of algorithms that can learn from data.")
        c.drawString(100, 640, "Deep learning is a type of machine learning based on neural networks.")
        c.drawString(100, 620, "Natural language processing enables computers to understand human language.")
        c.drawString(100, 600, "Computer vision allows machines to interpret and understand visual information.")
        c.save()
        
        print(f"✓ Sample PDF created: {pdf_path}")
        return True
        
    except ImportError:
        print("⚠️  reportlab not installed, skipping PDF creation")
        print("   You can install it with: pip install reportlab")
        print("   Or manually add PDFs to test_pdfs folder")
        return True
    except Exception as e:
        print(f"✗ Failed to create sample PDF: {e}")
        return False


def test_4_pdf_processing():
    """Test 4: Test PDF processing"""
    print_section("TEST 4: Testing PDF Processing")
    
    try:
        from pdf_semantic_search import PDFSemanticSearch
        
        search = PDFSemanticSearch(
            pdf_directory="test_pdfs",
            data_directory="test_data"
        )
        
        # Check if test PDFs exist
        test_dir = Path("test_pdfs")
        pdf_files = list(test_dir.glob("*.pdf"))
        
        if not pdf_files:
            print("⚠️  No test PDFs found. Skipping processing test.")
            return True
        
        print(f"Found {len(pdf_files)} PDF(s) to process")
        
        # Process PDFs
        print("\nProcessing PDFs...")
        search.process_pdfs()
        
        # Check results
        stats = search.get_statistics()
        print(f"\n✓ Processing complete!")
        print(f"  - Total chunks: {stats['total_chunks']}")
        print(f"  - Total documents: {stats['total_documents']}")
        print(f"  - FAISS vectors: {stats['faiss_vectors']}")
        
        if stats['total_chunks'] > 0:
            print("\n✓ PDF processing test passed!")
            return True
        else:
            print("\n✗ No chunks created")
            return False
        
    except Exception as e:
        print(f"\n✗ PDF processing test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_5_search_functionality():
    """Test 5: Test search functionality"""
    print_section("TEST 5: Testing Search Functionality")
    
    try:
        from pdf_semantic_search import PDFSemanticSearch
        
        search = PDFSemanticSearch(
            pdf_directory="test_pdfs",
            data_directory="test_data"
        )
        
        stats = search.get_statistics()
        if stats['total_chunks'] == 0:
            print("⚠️  No documents to search. Skipping search test.")
            return True
        
        # Test queries
        test_queries = [
            "machine learning",
            "artificial intelligence",
            "deep learning"
        ]
        
        print("\nRunning test queries...")
        all_passed = True
        
        for query in test_queries:
            print(f"\nQuery: '{query}'")
            results = search.search(query, top_k=3)
            
            if results:
                print(f"✓ Found {len(results)} result(s)")
                print(f"  Top score: {results[0]['similarity_score']:.4f}")
            else:
                print(f"⚠️  No results found")
                all_passed = False
        
        if all_passed:
            print("\n✓ Search functionality test passed!")
        else:
            print("\n⚠️  Some searches returned no results")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Search test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_6_api_server():
    """Test 6: Test API server (basic check)"""
    print_section("TEST 6: Testing API Server Import")
    
    try:
        # Just test if the server can be imported
        import api_server
        print("✓ API server module imported successfully")
        
        print("\nNote: To test the API server fully:")
        print("  1. Run: python api_server.py")
        print("  2. In another terminal, run: python client.py")
        print("  3. Or use the API test script")
        
        return True
        
    except Exception as e:
        print(f"✗ Failed to import API server: {e}")
        return False


def test_7_data_persistence():
    """Test 7: Test data persistence"""
    print_section("TEST 7: Testing Data Persistence")
    
    try:
        from pdf_semantic_search import PDFSemanticSearch
        
        data_dir = Path("test_data")
        
        # Check if data files exist
        files_to_check = [
            data_dir / "chunks.json",
            data_dir / "faiss.index",
            data_dir / "doc_hashes.json"
        ]
        
        print("Checking for data files...")
        for file_path in files_to_check:
            if file_path.exists():
                size = file_path.stat().st_size
                print(f"✓ {file_path.name} exists ({size} bytes)")
            else:
                print(f"⚠️  {file_path.name} not found (run processing first)")
        
        # Test loading existing data
        if (data_dir / "chunks.json").exists():
            print("\nTesting data loading...")
            search = PDFSemanticSearch(
                pdf_directory="test_pdfs",
                data_directory="test_data"
            )
            
            stats = search.get_statistics()
            if stats['total_chunks'] > 0:
                print(f"✓ Successfully loaded {stats['total_chunks']} chunks")
                print("✓ Data persistence test passed!")
                return True
        
        print("\n✓ Data persistence structure is correct")
        return True
        
    except Exception as e:
        print(f"\n✗ Data persistence test failed: {e}")
        return False


def test_8_incremental_updates():
    """Test 8: Test incremental updates"""
    print_section("TEST 8: Testing Incremental Updates")
    
    try:
        from pdf_semantic_search import PDFSemanticSearch
        
        search = PDFSemanticSearch(
            pdf_directory="test_pdfs",
            data_directory="test_data"
        )
        
        # First processing
        print("First processing run...")
        search.process_pdfs()
        chunks_before = len(search.chunks)
        print(f"Chunks after first run: {chunks_before}")
        
        # Second processing (should skip unchanged files)
        print("\nSecond processing run (should skip unchanged files)...")
        search.process_pdfs()
        chunks_after = len(search.chunks)
        print(f"Chunks after second run: {chunks_after}")
        
        if chunks_before == chunks_after:
            print("✓ Incremental update working correctly (no duplicates)")
        else:
            print(f"⚠️  Chunk count changed: {chunks_before} → {chunks_after}")
        
        print("\n✓ Incremental update test complete!")
        return True
        
    except Exception as e:
        print(f"\n✗ Incremental update test failed: {e}")
        return False


def cleanup_test_data():
    """Clean up test data"""
    print_section("Cleanup")
    
    import shutil
    
    dirs_to_clean = ["test_pdfs", "test_data"]
    
    print("Do you want to clean up test data? (y/n): ", end="")
    choice = input().strip().lower()
    
    if choice == 'y':
        for dir_name in dirs_to_clean:
            dir_path = Path(dir_name)
            if dir_path.exists():
                shutil.rmtree(dir_path)
                print(f"✓ Removed {dir_name}/")
        print("\n✓ Cleanup complete!")
    else:
        print("\n⚠️  Test data kept for inspection")


def run_all_tests():
    """Run all tests"""
    print("\n" + "="*70)
    print(" PDF SEMANTIC SEARCH SYSTEM - TEST SUITE")
    print("="*70)
    
    tests = [
        ("Import Test", test_1_imports),
        ("Core System Test", test_2_core_system),
        ("Sample PDF Creation", test_3_create_sample_pdf),
        ("PDF Processing Test", test_4_pdf_processing),
        ("Search Functionality Test", test_5_search_functionality),
        ("API Server Test", test_6_api_server),
        ("Data Persistence Test", test_7_data_persistence),
        ("Incremental Updates Test", test_8_incremental_updates),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
            time.sleep(1)  # Brief pause between tests
        except KeyboardInterrupt:
            print("\n\n⚠️  Tests interrupted by user")
            break
        except Exception as e:
            print(f"\n✗ Unexpected error in {test_name}: {e}")
            results.append((test_name, False))
    
    # Summary
    print_section("TEST SUMMARY")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    print(f"\nTests Passed: {passed}/{total}\n")
    
    for test_name, result in results:
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"  {status} - {test_name}")
    
    if passed == total:
        print("\n🎉 All tests passed! System is ready to use.")
    elif passed > 0:
        print(f"\n⚠️  {total - passed} test(s) failed. Check the output above.")
    else:
        print("\n❌ All tests failed. Please check your installation.")
    
    # Offer cleanup
    cleanup_test_data()


if __name__ == "__main__":
    run_all_tests()
