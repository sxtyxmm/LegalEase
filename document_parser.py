import os
import re
import logging
from typing import List, Dict, Optional, Tuple
from pathlib import Path
import PyPDF2
from docx import Document


class DocumentParser:
    """Handles parsing of PDF, DOCX, and TXT files."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.supported_formats = ['.pdf', '.docx', '.txt']
    
    def is_supported_format(self, file_path: str) -> bool:
        """Check if the file format is supported."""
        return Path(file_path).suffix.lower() in self.supported_formats
    
    def parse_document(self, file_path: str) -> Optional[str]:
        """Parse document and return extracted text."""
        if not os.path.exists(file_path):
            self.logger.error(f"File not found: {file_path}")
            return None
        
        if not self.is_supported_format(file_path):
            self.logger.error(f"Unsupported file format: {file_path}")
            return None
        
        file_extension = Path(file_path).suffix.lower()
        
        try:
            if file_extension == '.pdf':
                return self._parse_pdf(file_path)
            elif file_extension == '.docx':
                return self._parse_docx(file_path)
            elif file_extension == '.txt':
                return self._parse_txt(file_path)
        except Exception as e:
            self.logger.error(f"Error parsing {file_path}: {str(e)}")
            return None
    
    def _parse_pdf(self, file_path: str) -> str:
        """Extract text from PDF file."""
        text_content = []
        
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            for page_num, page in enumerate(pdf_reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text.strip():
                        text_content.append(page_text)
                except Exception as e:
                    self.logger.warning(f"Error reading page {page_num}: {str(e)}")
        
        return '\n\n'.join(text_content)
    
    def _parse_docx(self, file_path: str) -> str:
        """Extract text from DOCX file."""
        doc = Document(file_path)
        text_content = []
        
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_content.append(paragraph.text.strip())
        
        return '\n\n'.join(text_content)
    
    def _parse_txt(self, file_path: str) -> str:
        """Read text from TXT file."""
        encodings = ['utf-8', 'latin-1', 'cp1252']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as file:
                    return file.read()
            except UnicodeDecodeError:
                continue
        
        raise ValueError(f"Could not decode file {file_path} with any supported encoding")


class DocumentSectioner:
    """Handles sectioning and chunking of legal documents."""
    
    def __init__(self, max_chunk_size: int = 2000):
        self.max_chunk_size = max_chunk_size
        self.logger = logging.getLogger(__name__)
    
    def section_document(self, text: str) -> List[Dict[str, str]]:
        """Break document into logical sections."""
        # First try to identify structured sections
        structured_sections = self._identify_structured_sections(text)
        
        if structured_sections:
            return structured_sections
        
        # Fallback to paragraph-based chunking
        return self._chunk_by_paragraphs(text)
    
    def _identify_structured_sections(self, text: str) -> List[Dict[str, str]]:
        """Identify numbered or titled sections in legal documents."""
        sections = []
        
        # Common legal document section patterns
        section_patterns = [
            r'^\s*(\d+\.?\s+[A-Z][^.]*\.?)$',  # Numbered sections
            r'^\s*([A-Z][A-Z\s]+)$',          # ALL CAPS titles
            r'^\s*(\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*:)',  # Title Case with colon
            r'^\s*(ARTICLE\s+[IVX\d]+.*?)$',  # Articles
            r'^\s*(SECTION\s+\d+.*?)$'        # Sections
        ]
        
        lines = text.split('\n')
        current_section = {'title': 'Introduction', 'content': ''}
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if line matches any section pattern
            is_section_header = False
            for pattern in section_patterns:
                if re.match(pattern, line, re.IGNORECASE):
                    # Save previous section if it has content
                    if current_section['content'].strip():
                        sections.append(current_section.copy())
                    
                    # Start new section
                    current_section = {
                        'title': line,
                        'content': ''
                    }
                    is_section_header = True
                    break
            
            if not is_section_header:
                current_section['content'] += line + '\n'
        
        # Add the last section
        if current_section['content'].strip():
            sections.append(current_section)
        
        # If no clear structure found, return empty list for fallback
        if len(sections) <= 1 and sections[0]['title'] == 'Introduction':
            return []
        
        return sections
    
    def _chunk_by_paragraphs(self, text: str) -> List[Dict[str, str]]:
        """Chunk document by paragraphs when no clear structure is found."""
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
        sections = []
        
        current_chunk = ''
        chunk_num = 1
        
        for paragraph in paragraphs:
            # If adding this paragraph would exceed max size, save current chunk
            if len(current_chunk) + len(paragraph) > self.max_chunk_size and current_chunk:
                sections.append({
                    'title': f'Section {chunk_num}',
                    'content': current_chunk.strip()
                })
                current_chunk = paragraph + '\n\n'
                chunk_num += 1
            else:
                current_chunk += paragraph + '\n\n'
        
        # Add the last chunk
        if current_chunk.strip():
            sections.append({
                'title': f'Section {chunk_num}',
                'content': current_chunk.strip()
            })
        
        return sections
    
    def extract_key_terms(self, text: str) -> List[str]:
        """Extract potential key legal terms from the text."""
        # Common legal keywords and phrases
        legal_patterns = [
            r'\b(agree|agreement|contract|terms|conditions)\b',
            r'\b(liable|liability|responsible|responsibility)\b',
            r'\b(terminate|termination|cancel|cancellation)\b',
            r'\b(privacy|confidential|data|personal information)\b',
            r'\b(payment|fee|cost|charge|billing)\b',
            r'\b(warranty|guarantee|disclaim)\b',
            r'\b(intellectual property|copyright|trademark)\b'
        ]
        
        found_terms = set()
        text_lower = text.lower()
        
        for pattern in legal_patterns:
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            found_terms.update(matches)
        
        return sorted(list(found_terms))
