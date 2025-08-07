import streamlit as st
import tempfile
import os
from pathlib import Path
import logging
from explainer import LegalDocumentExplainer


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def initialize_session_state():
    """Initialize Streamlit session state variables."""
    if 'explainer' not in st.session_state:
        st.session_state.explainer = None
    if 'document_processed' not in st.session_state:
        st.session_state.document_processed = False
    if 'current_result' not in st.session_state:
        st.session_state.current_result = None
    if 'model_initialized' not in st.session_state:
        st.session_state.model_initialized = False


def initialize_model():
    """Initialize the LegalEase explainer."""
    if not st.session_state.model_initialized:
        with st.spinner("Initializing Mistral 7B model via Ollama..."):
            try:
                explainer = LegalDocumentExplainer()
                if explainer.initialize():
                    st.session_state.explainer = explainer
                    st.session_state.model_initialized = True
                    st.success("Model initialized successfully!")
                    return True
                else:
                    st.error("""
                    Failed to initialize Mistral 7B model. Please ensure:
                    1. Ollama is installed and running
                    2. Run 'ollama serve' to start the server  
                    3. Pull Mistral 7B with 'ollama pull mistral:7b'
                    """)
                    return False
            except Exception as e:
                st.error(f"Error initializing model: {str(e)}")
                return False
    return True


def display_section(section, section_num):
    """Display a section explanation in the UI."""
    with st.expander(f"Section {section_num}: {section['title']}", expanded=False):
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("Clause Type")
            st.write(section['clause_type'])
            
            st.subheader("Word Count")
            st.write(section['word_count'])
            
            if section['key_points']:
                st.subheader("Key Points")
                for i, point in enumerate(section['key_points'], 1):
                    st.write(f"• {point}")
        
        with col2:
            st.subheader("Original Text (Preview)")
            original_preview = section['original_text'][:300]
            if len(section['original_text']) > 300:
                original_preview += "... [click to expand for full text]"
            st.text_area("", original_preview, height=150, key=f"original_{section_num}", disabled=True)
            
        st.subheader("Plain English Explanation")
        st.write(section['plain_english'])
        
        if st.button(f"Show Full Original Text - Section {section_num}", key=f"full_text_{section_num}"):
            st.text_area("Full Original Text", section['original_text'], height=200, key=f"full_original_{section_num}")


def main():
    st.set_page_config(
        page_title="LegalEase - Legal Document Explainer",
        page_icon="⚖️",
        layout="wide"
    )
    
    initialize_session_state()
    
    st.title("LegalEase - Local Legal Document Explainer")
    st.markdown("Upload a legal document (PDF, DOCX, or TXT) to get plain English explanations.")
    
    # Sidebar for settings and info
    with st.sidebar:
        st.header("About LegalEase")
        st.markdown("""
        LegalEase uses local AI (Mistral 7B) to explain legal documents in plain English.
        
        **Features:**
        - Completely offline and private
        - Supports PDF, DOCX, and TXT files
        - Section-by-section analysis
        - Interactive Q&A
        - No data leaves your computer
        """)
        
        st.header("Requirements")
        st.markdown("""
        - Ollama installed and running
        - Mistral 7B model pulled
        - 8-16 GB RAM recommended
        """)
        
        if st.button("Check Model Status"):
            if st.session_state.explainer:
                if st.session_state.explainer.llm.check_ollama_status():
                    st.success("Model is ready!")
                else:
                    st.error("Model not available. Please check Ollama setup.")
    
    # Initialize model
    if not initialize_model():
        st.stop()
    
    # File upload
    uploaded_file = st.file_uploader(
        "Choose a legal document",
        type=['pdf', 'docx', 'txt'],
        help="Upload a PDF, DOCX, or TXT file containing legal text"
    )
    
    if uploaded_file is not None:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(uploaded_file.name).suffix) as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            tmp_file_path = tmp_file.name
        
        if st.button("Process Document", type="primary"):
            try:
                with st.spinner(f"Processing {uploaded_file.name}..."):
                    result = st.session_state.explainer.process_document(tmp_file_path)
                    
                    if result:
                        st.session_state.current_result = result
                        st.session_state.document_processed = True
                        st.success(f"Document processed successfully! Found {result['total_sections']} sections.")
                    else:
                        st.error("Failed to process document. Please check the file format and try again.")
            
            except Exception as e:
                st.error(f"Error processing document: {str(e)}")
            
            finally:
                # Clean up temp file
                try:
                    os.unlink(tmp_file_path)
                except:
                    pass
    
    # Display results if document is processed
    if st.session_state.document_processed and st.session_state.current_result:
        result = st.session_state.current_result
        
        st.header("Document Analysis Results")
        
        # Document overview
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Sections Found", result['total_sections'])
        
        stats = st.session_state.explainer.get_document_stats()
        if stats:
            with col2:
                st.metric("Total Words", stats['total_words'])
            with col3:
                st.metric("Reading Time", f"{stats['estimated_reading_time']} min")
        
        # Document summary
        st.subheader("Document Summary")
        st.write(result['summary'])
        
        # Key terms
        if result['key_terms']:
            st.subheader("Key Terms Found")
            st.write(", ".join(result['key_terms'][:15]))
        
        # Section-by-section analysis
        st.header("Section-by-Section Analysis")
        
        for i, section in enumerate(result['sections'], 1):
            display_section(section, i)
        
        # Q&A Interface
        st.header("Ask Questions About This Document")
        
        question = st.text_input("Enter your question:", placeholder="e.g., What are my cancellation rights?")
        
        if st.button("Get Answer") and question:
            with st.spinner("Generating answer..."):
                try:
                    answer = st.session_state.explainer.answer_question(question)
                    if answer:
                        st.subheader("Answer:")
                        st.write(answer)
                    else:
                        st.warning("Sorry, I couldn't generate an answer to that question.")
                except Exception as e:
                    st.error(f"Error generating answer: {str(e)}")
        
        # Export functionality
        st.header("Export Results")
        
        if st.button("Generate Text Report"):
            report = generate_text_report(result, stats)
            st.download_button(
                label="Download Report",
                data=report,
                file_name=f"legalease_analysis_{Path(result['file_path']).stem}.txt",
                mime="text/plain"
            )


def generate_text_report(result, stats):
    """Generate a text report of the analysis."""
    report_lines = []
    report_lines.append("LegalEase Document Analysis Report")
    report_lines.append("=" * 50)
    report_lines.append(f"File: {Path(result['file_path']).name}")
    report_lines.append(f"Processed: {result['total_sections']} sections")
    
    if stats:
        report_lines.append(f"Total words: {stats['total_words']}")
        report_lines.append(f"Estimated reading time: {stats['estimated_reading_time']} minutes")
    
    report_lines.append("")
    report_lines.append("DOCUMENT SUMMARY:")
    report_lines.append(result['summary'])
    
    if result['key_terms']:
        report_lines.append("")
        report_lines.append("KEY TERMS:")
        report_lines.append(", ".join(result['key_terms']))
    
    report_lines.append("")
    report_lines.append("SECTION ANALYSIS:")
    report_lines.append("=" * 30)
    
    for i, section in enumerate(result['sections'], 1):
        report_lines.append(f"\nSection {i}: {section['title']}")
        report_lines.append(f"Type: {section['clause_type']}")
        report_lines.append(f"Word count: {section['word_count']}")
        report_lines.append("")
        report_lines.append("Plain English Explanation:")
        report_lines.append(section['plain_english'])
        
        if section['key_points']:
            report_lines.append("")
            report_lines.append("Key Points:")
            for point in section['key_points']:
                report_lines.append(f"• {point}")
        
        report_lines.append("-" * 50)
    
    return "\n".join(report_lines)


if __name__ == "__main__":
    main()
