import logging
import sys
import argparse
from pathlib import Path
from explainer import LegalDocumentExplainer


def setup_logging(verbose: bool = False):
    """Set up logging configuration."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )


def print_section_explanation(section: dict, section_num: int):
    """Print a formatted section explanation."""
    print(f"\n{'='*80}")
    print(f"SECTION {section_num}: {section['title']}")
    print(f"{'='*80}")
    print(f"Type: {section['clause_type']}")
    print(f"Word count: {section['word_count']}")
    
    print(f"\nORIGINAL TEXT:")
    print("-" * 40)
    original_preview = section['original_text'][:300]
    if len(section['original_text']) > 300:
        original_preview += "... [truncated]"
    print(original_preview)
    
    print(f"\nPLAIN ENGLISH EXPLANATION:")
    print("-" * 40)
    print(section['plain_english'])
    
    if section['key_points']:
        print(f"\nKEY POINTS:")
        print("-" * 40)
        for i, point in enumerate(section['key_points'], 1):
            print(f"{i}. {point}")


def main():
    parser = argparse.ArgumentParser(
        description="LegalEase - Local Legal Document Explainer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py document.pdf
  python main.py terms_of_service.docx --verbose
  python main.py privacy_policy.txt --interactive
        """
    )
    
    parser.add_argument(
        'file_path',
        help='Path to the legal document (PDF, DOCX, or TXT)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    parser.add_argument(
        '--interactive', '-i',
        action='store_true',
        help='Enable interactive Q&A mode after processing'
    )
    
    parser.add_argument(
        '--output', '-o',
        help='Save explanation to file (optional)'
    )
    
    args = parser.parse_args()
    
    setup_logging(args.verbose)
    logger = logging.getLogger(__name__)
    
    # Validate input file
    file_path = Path(args.file_path)
    if not file_path.exists():
        print(f"Error: File '{args.file_path}' does not exist.")
        sys.exit(1)
    
    if not file_path.suffix.lower() in ['.pdf', '.docx', '.txt']:
        print(f"Error: Unsupported file format '{file_path.suffix}'. Supported formats: PDF, DOCX, TXT")
        sys.exit(1)
    
    print("LegalEase - Local Legal Document Explainer")
    print("=" * 50)
    print(f"Processing: {file_path.name}")
    print("Initializing Mistral 7B model via Ollama...")
    
    # Initialize the explainer
    explainer = LegalDocumentExplainer()
    if not explainer.initialize():
        print("Error: Failed to initialize Mistral 7B model.")
        print("Please ensure Ollama is installed and running:")
        print("1. Install Ollama from https://ollama.ai")
        print("2. Run 'ollama serve' to start the server")
        print("3. Pull Mistral 7B with 'ollama pull mistral:7b'")
        sys.exit(1)
    
    print("Model ready! Processing document...")
    
    # Process the document
    try:
        result = explainer.process_document(str(file_path))
        if not result:
            print("Error: Failed to process document.")
            sys.exit(1)
    except Exception as e:
        logger.error(f"Error processing document: {str(e)}")
        print(f"Error: {str(e)}")
        sys.exit(1)
    
    # Display results
    print(f"\nDOCUMENT ANALYSIS COMPLETE")
    print("=" * 50)
    print(f"File: {result['file_path']}")
    print(f"Sections processed: {result['total_sections']}")
    
    # Show document statistics
    stats = explainer.get_document_stats()
    if stats:
        print(f"Total words: {stats['total_words']}")
        print(f"Estimated reading time: {stats['estimated_reading_time']} minutes")
    
    print(f"\nDOCUMENT SUMMARY:")
    print("-" * 30)
    print(result['summary'])
    
    if result['key_terms']:
        print(f"\nKEY TERMS FOUND:")
        print("-" * 30)
        print(", ".join(result['key_terms'][:10]))
    
    # Display section explanations
    for i, section in enumerate(result['sections'], 1):
        print_section_explanation(section, i)
    
    # Save output if requested
    if args.output:
        try:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(f"LegalEase Document Analysis\n")
                f.write(f"File: {result['file_path']}\n")
                f.write(f"Processed: {result['total_sections']} sections\n\n")
                f.write(f"Summary: {result['summary']}\n\n")
                
                for i, section in enumerate(result['sections'], 1):
                    f.write(f"\nSection {i}: {section['title']}\n")
                    f.write(f"Type: {section['clause_type']}\n")
                    f.write(f"Explanation: {section['plain_english']}\n")
                    f.write("-" * 50 + "\n")
            
            print(f"\nAnalysis saved to: {args.output}")
        except Exception as e:
            print(f"Warning: Could not save output to file: {str(e)}")
    
    # Interactive Q&A mode
    if args.interactive:
        print(f"\n{'='*80}")
        print("INTERACTIVE Q&A MODE")
        print("Ask questions about the document (type 'quit' to exit)")
        print("=" * 80)
        
        while True:
            try:
                question = input("\nYour question: ").strip()
                if not question:
                    continue
                
                if question.lower() in ['quit', 'exit', 'q']:
                    break
                
                print("Thinking...")
                answer = explainer.answer_question(question)
                
                if answer:
                    print(f"\nAnswer:")
                    print("-" * 20)
                    print(answer)
                else:
                    print("Sorry, I couldn't generate an answer to that question.")
                    
            except KeyboardInterrupt:
                break
            except EOFError:
                break
        
        print("\nGoodbye!")


if __name__ == "__main__":
    main()
