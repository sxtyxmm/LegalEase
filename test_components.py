#!/usr/bin/env python3
"""
Test script for LegalEase components
"""

import sys
import logging
from pathlib import Path

# Test document parser
def test_document_parser():
    """Test document parsing functionality."""
    print("Testing Document Parser...")
    
    try:
        from document_parser import DocumentParser, DocumentSectioner
        
        parser = DocumentParser()
        sectioner = DocumentSectioner()
        
        # Test with sample text file
        sample_file = "sample_terms_of_service.txt"
        if Path(sample_file).exists():
            text = parser.parse_document(sample_file)
            if text:
                print(f"✓ Document parsing successful ({len(text)} characters)")
                
                sections = sectioner.section_document(text)
                print(f"✓ Document sectioning successful ({len(sections)} sections)")
                return True
            else:
                print("✗ Document parsing failed")
                return False
        else:
            print("⚠ Sample document not found - skipping parser test")
            return True
            
    except Exception as e:
        print(f"✗ Document parser test failed: {str(e)}")
        return False


def test_llm_interface():
    """Test LLM interface (without actually calling the model)."""
    print("Testing LLM Interface...")
    
    try:
        from llm_interface import OllamaInterface, PromptTemplates
        
        llm = OllamaInterface()
        templates = PromptTemplates()
        
        # Test template formatting
        test_prompt = templates.SUMMARIZATION_PROMPT.format(legal_text="Test legal text")
        if "Test legal text" in test_prompt:
            print("✓ Prompt templates working")
        else:
            print("✗ Prompt templates failed")
            return False
            
        # Check Ollama status (won't fail if not available)
        status = llm.check_ollama_status()
        if status:
            print("✓ Ollama and Mistral 7B available")
        else:
            print("⚠ Ollama/Mistral 7B not available (this is OK for basic testing)")
        
        return True
        
    except Exception as e:
        print(f"✗ LLM interface test failed: {str(e)}")
        return False


def test_explainer():
    """Test main explainer class."""
    print("Testing Document Explainer...")
    
    try:
        from explainer import LegalDocumentExplainer
        
        explainer = LegalDocumentExplainer()
        
        # Test initialization (without actually initializing the model)
        print("✓ Explainer class instantiated successfully")
        
        # Test document stats with no document loaded
        stats = explainer.get_document_stats()
        if isinstance(stats, dict):
            print("✓ Document stats method working")
        else:
            print("✗ Document stats method failed")
            return False
            
        return True
        
    except Exception as e:
        print(f"✗ Explainer test failed: {str(e)}")
        return False


def test_interfaces():
    """Test CLI and API interfaces."""
    print("Testing Interfaces...")
    
    try:
        # Test CLI imports
        import main
        print("✓ CLI interface imports successfully")
        
        # Test API imports
        import api
        print("✓ API interface imports successfully")
        
        # Test Streamlit frontend imports
        import frontend
        print("✓ Streamlit frontend imports successfully")
        
        return True
        
    except Exception as e:
        print(f"✗ Interface test failed: {str(e)}")
        return False


def main():
    """Run all tests."""
    print("LegalEase Component Tests")
    print("=" * 40)
    
    # Suppress logging during tests
    logging.getLogger().setLevel(logging.CRITICAL)
    
    tests = [
        test_document_parser,
        test_llm_interface,
        test_explainer,
        test_interfaces
    ]
    
    passed = 0
    total = len(tests)
    
    for test_func in tests:
        try:
            if test_func():
                passed += 1
            print()  # Empty line between tests
        except Exception as e:
            print(f"✗ Test {test_func.__name__} crashed: {str(e)}")
            print()
    
    print("=" * 40)
    print(f"Tests passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed! LegalEase is ready to use.")
        print("\nNext steps:")
        print("1. Ensure Ollama is installed: curl -fsSL https://ollama.ai/install.sh | sh")
        print("2. Start Ollama: ollama serve")
        print("3. Pull Mistral 7B: ollama pull mistral:7b")
        print("4. Try: python main.py sample_terms_of_service.txt")
        return 0
    else:
        print("⚠ Some tests failed. Check dependencies and try again.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
