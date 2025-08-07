import logging
from typing import List, Dict, Optional, Tuple
from document_parser import DocumentParser, DocumentSectioner
from llm_interface import OllamaInterface, PromptTemplates


class LegalDocumentExplainer:
    """Main class for explaining legal documents using local LLM."""
    
    def __init__(self, model_name: str = "mistral:7b"):
        self.parser = DocumentParser()
        self.sectioner = DocumentSectioner()
        self.llm = OllamaInterface(model_name)
        self.templates = PromptTemplates()
        self.logger = logging.getLogger(__name__)
        
        # Store processed document for Q&A
        self.current_document = None
        self.current_sections = None
        
    def initialize(self) -> bool:
        """Initialize the explainer by setting up the LLM."""
        return self.llm.initialize()
    
    def process_document(self, file_path: str) -> Optional[Dict]:
        """Process a legal document and return structured explanations."""
        self.logger.info(f"Processing document: {file_path}")
        
        # Parse the document
        raw_text = self.parser.parse_document(file_path)
        if not raw_text:
            self.logger.error("Failed to parse document")
            return None
        
        # Section the document
        sections = self.sectioner.section_document(raw_text)
        if not sections:
            self.logger.error("Failed to section document")
            return None
        
        # Store for Q&A functionality
        self.current_document = raw_text
        self.current_sections = sections
        
        # Process each section
        processed_sections = []
        for i, section in enumerate(sections):
            self.logger.info(f"Processing section {i+1}/{len(sections)}: {section['title']}")
            
            section_explanation = self._explain_section(section)
            if section_explanation:
                processed_sections.append(section_explanation)
        
        # Extract key terms
        key_terms = self.sectioner.extract_key_terms(raw_text)
        
        result = {
            'file_path': file_path,
            'total_sections': len(processed_sections),
            'sections': processed_sections,
            'key_terms': key_terms,
            'summary': self._generate_document_summary(processed_sections)
        }
        
        return result
    
    def _explain_section(self, section: Dict[str, str]) -> Optional[Dict]:
        """Explain a single section of the document."""
        section_text = section['content']
        
        if len(section_text.strip()) < 10:  # Skip very short sections
            return None
        
        # Generate plain English explanation
        prompt = self.templates.SUMMARIZATION_PROMPT.format(legal_text=section_text)
        explanation = self.llm.generate_response(prompt)
        
        if not explanation:
            self.logger.warning(f"Failed to generate explanation for section: {section['title']}")
            return None
        
        # Identify clause type
        clause_prompt = self.templates.CLAUSE_IDENTIFIER_PROMPT.format(clause_text=section_text[:500])
        clause_type = self.llm.generate_response(clause_prompt, max_tokens=100)
        
        return {
            'title': section['title'],
            'original_text': section_text,
            'plain_english': explanation,
            'clause_type': clause_type or "General clause",
            'word_count': len(section_text.split()),
            'key_points': self._extract_key_points(explanation)
        }
    
    def _extract_key_points(self, explanation: str) -> List[str]:
        """Extract key points from the explanation."""
        # Simple extraction based on sentence patterns
        sentences = explanation.split('.')
        key_points = []
        
        key_indicators = [
            'important', 'must', 'required', 'cannot', 'prohibited',
            'liable', 'responsible', 'right to', 'obligation', 'fee'
        ]
        
        for sentence in sentences:
            sentence = sentence.strip()
            if any(indicator in sentence.lower() for indicator in key_indicators):
                if len(sentence) > 20:  # Avoid very short fragments
                    key_points.append(sentence + '.')
        
        return key_points[:5]  # Return top 5 key points
    
    def _generate_document_summary(self, sections: List[Dict]) -> str:
        """Generate an overall summary of the document."""
        if not sections:
            return "Unable to generate summary."
        
        # Combine key points from all sections
        all_key_points = []
        section_types = []
        
        for section in sections:
            all_key_points.extend(section.get('key_points', []))
            if section.get('clause_type'):
                section_types.append(section['clause_type'])
        
        # Create a simple summary
        summary_parts = []
        
        if section_types:
            unique_types = list(set(section_types))
            summary_parts.append(f"This document contains {len(sections)} sections covering: {', '.join(unique_types[:5])}.")
        
        if all_key_points:
            summary_parts.append(f"Key points include: {' '.join(all_key_points[:3])}")
        
        return ' '.join(summary_parts) if summary_parts else "Document processed successfully."
    
    def answer_question(self, question: str) -> Optional[str]:
        """Answer a question about the current document."""
        if not self.current_document or not self.current_sections:
            return "No document currently loaded. Please process a document first."
        
        # Find the most relevant sections for the question
        relevant_context = self._find_relevant_context(question)
        
        # Generate answer using Q&A prompt
        prompt = self.templates.QA_PROMPT.format(
            context=relevant_context,
            question=question
        )
        
        answer = self.llm.generate_response(prompt)
        return answer
    
    def _find_relevant_context(self, question: str, max_context_length: int = 1500) -> str:
        """Find the most relevant sections to answer the question."""
        question_lower = question.lower()
        question_words = set(question_lower.split())
        
        # Score sections based on keyword overlap
        section_scores = []
        for section in self.current_sections:
            section_text = section['content'].lower()
            section_words = set(section_text.split())
            
            # Calculate overlap score
            overlap = len(question_words.intersection(section_words))
            section_scores.append((overlap, section))
        
        # Sort by relevance
        section_scores.sort(key=lambda x: x[0], reverse=True)
        
        # Combine top sections until we hit the context length limit
        context_parts = []
        current_length = 0
        
        for score, section in section_scores:
            if score == 0:  # No relevant keywords found
                break
            
            section_text = f"Section: {section['title']}\n{section['content']}\n"
            if current_length + len(section_text) > max_context_length:
                break
            
            context_parts.append(section_text)
            current_length += len(section_text)
        
        return '\n'.join(context_parts) if context_parts else self.current_document[:max_context_length]
    
    def get_document_stats(self) -> Dict:
        """Get statistics about the current document."""
        if not self.current_document or not self.current_sections:
            return {}
        
        total_words = len(self.current_document.split())
        total_chars = len(self.current_document)
        
        return {
            'total_sections': len(self.current_sections),
            'total_words': total_words,
            'total_characters': total_chars,
            'average_section_length': total_words // len(self.current_sections) if self.current_sections else 0,
            'estimated_reading_time': max(1, total_words // 200)  # Assume 200 words per minute
        }
