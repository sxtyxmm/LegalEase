# LegalEase Example Usage

This document provides sample usage patterns and expected outputs for LegalEase.

## Command Line Examples

### Basic Document Processing
```bash
python main.py sample_terms_of_service.txt
```

**Expected Output Structure:**
```
LegalEase - Local Legal Document Explainer
==================================================
Processing: sample_terms_of_service.txt
Initializing Mistral 7B model via Ollama...
Model ready! Processing document...

DOCUMENT ANALYSIS COMPLETE
==================================================
File: sample_terms_of_service.txt
Sections processed: 10
Total words: 800
Estimated reading time: 4 minutes

DOCUMENT SUMMARY:
This document contains 10 sections covering: Terms of service, Use license, Disclaimer, 
Liability limitations, Accuracy of materials. Key points include: You must accept these 
terms to use the website. The company limits its responsibility for damages.

KEY TERMS FOUND:
agreement, license, warranty, liable, termination, copyright

================================================================================
SECTION 1: 1. ACCEPTANCE OF TERMS
================================================================================
Type: Terms of service agreement
Word count: 45

ORIGINAL TEXT:
By accessing and using this website, you accept and agree to be bound by the 
terms and provision of this agreement...

PLAIN ENGLISH EXPLANATION:
This section means that just by visiting or using this website, you are 
automatically agreeing to follow all the rules in this document. If you don't 
want to agree to these rules, you shouldn't use the website at all.

KEY POINTS:
1. Using the website means you automatically agree to the terms.
2. If you don't agree, you must stop using the service.
```

### Interactive Q&A Mode
```bash
python main.py sample_terms_of_service.txt --interactive
```

**Sample Q&A Interaction:**
```
================================================================================
INTERACTIVE Q&A MODE
Ask questions about the document (type 'quit' to exit)
================================================================================

Your question: Can the company terminate my access without warning?

Answer:
Yes, according to the termination section, the company can end your access to 
their service at any time, with or without giving you a reason, and with or 
without warning you first. Once they terminate your access, you immediately 
lose all rights to use the service.

Your question: What happens if I break the license terms?

Answer:
If you violate the license restrictions (like copying materials commercially 
or trying to reverse engineer their software), your license will automatically 
end. The company can also terminate it at any time. When this happens, you must 
destroy any downloaded materials you have.

Your question: quit
```

## Web Interface Example

Launch with:
```bash
streamlit run frontend.py
```

**Features Available:**
- File upload (drag & drop)
- Document processing progress bar
- Section-by-section analysis with expandable cards
- Document statistics dashboard
- Interactive Q&A interface
- Export functionality for analysis reports

## REST API Example

Start server:
```bash
python api.py
```

**Sample API Usage:**
```python
import requests

# Upload and process document
with open('sample_terms_of_service.txt', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/upload',
        files={'file': f}
    )

result = response.json()
print(f"Processed {result['total_sections']} sections")

# Ask a question
question_response = requests.post(
    'http://localhost:8000/question',
    json={'question': 'What are the termination conditions?'}
)

answer = question_response.json()
print(f"Answer: {answer['answer']}")
```

## Sample Output Formats

### Plain English Translation Examples

**Legal Text:**
"Company makes no warranties, expressed or implied, and hereby disclaims and 
negates all other warranties including without limitation, implied warranties 
or conditions of merchantability, fitness for a particular purpose, or 
non-infringement of intellectual property."

**Plain English:**
"The company is not making any promises about their service working properly. 
They're saying they won't guarantee that it will work for what you need it for, 
that it's suitable for business use, or that it won't violate anyone else's 
copyrights or patents."

**Legal Text:**
"In no event shall Company or its suppliers be liable for any damages including, 
without limitation, damages for loss of data or profit, or due to business 
interruption arising out of the use or inability to use the materials."

**Plain English:**
"If using this website causes you problems - like losing your data, losing money, 
or disrupting your business - the company says they won't pay for those damages. 
This applies even if the problems are caused by the website not working properly."

## Performance Expectations

**Processing Times (approximate):**
- Small document (1-2 pages): 30-60 seconds
- Medium document (5-10 pages): 2-5 minutes  
- Large document (20+ pages): 5-15 minutes

**System Resources:**
- RAM usage: 4-8 GB (for Mistral 7B model)
- CPU usage: High during processing, minimal at rest
- Storage: ~4GB for model + minimal for application

## Troubleshooting Examples

### Model Not Available
```
Error: Failed to initialize Mistral 7B model.
Please ensure Ollama is installed and running:
1. Install Ollama from https://ollama.ai
2. Run 'ollama serve' to start the server
3. Pull Mistral 7B with 'ollama pull mistral:7b'
```

### File Format Issues
```
Error: Unsupported file format '.doc'. Supported formats: PDF, DOCX, TXT
```

### Processing Errors
```
Error: Failed to parse document. Please check the file format and try again.
```

## Integration Examples

### Batch Processing Script
```python
import os
from pathlib import Path
from explainer import LegalDocumentExplainer

explainer = LegalDocumentExplainer()
explainer.initialize()

# Process all documents in a directory
for file_path in Path("legal_docs").glob("*.pdf"):
    print(f"Processing {file_path}...")
    result = explainer.process_document(str(file_path))
    
    if result:
        # Save analysis
        output_file = f"analysis_{file_path.stem}.txt"
        with open(output_file, 'w') as f:
            f.write(f"Analysis of {file_path}\n")
            f.write(f"Summary: {result['summary']}\n\n")
            
            for i, section in enumerate(result['sections']):
                f.write(f"Section {i+1}: {section['title']}\n")
                f.write(f"{section['plain_english']}\n\n")
```

This covers the main usage patterns and expected behaviors of LegalEase.
