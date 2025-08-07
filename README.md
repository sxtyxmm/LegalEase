# LegalEase - Local Legal Document Explainer

A complete, local, privacy-respecting legal document explainer that uses Mistral 7B to break down complex legal documents into plain English.

## Features

- **Completely Offline**: Uses local Mistral 7B model via Ollama - no data leaves your computer
- **Multi-Format Support**: Handles PDF, DOCX, and TXT files
- **Intelligent Sectioning**: Automatically breaks documents into logical sections
- **Plain English Explanations**: Converts legal jargon into understandable language
- **Interactive Q&A**: Ask questions about the processed document
- **Multiple Interfaces**: Command-line, web UI (Streamlit), and REST API
- **Privacy-First**: No cloud services, no data collection

## Architecture Overview

LegalEase consists of several modular components:

1. **Document Parser** (`document_parser.py`): Extracts text from PDF, DOCX, and TXT files
2. **Document Sectioner**: Intelligently breaks documents into logical sections
3. **LLM Interface** (`llm_interface.py`): Manages communication with Ollama/Mistral 7B
4. **Document Explainer** (`explainer.py`): Main orchestrator that processes documents and generates explanations
5. **Interfaces**: CLI (`main.py`), Web UI (`frontend.py`), and REST API (`api.py`)

## Technology Stack

- **AI Model**: Mistral 7B via Ollama (local inference)
- **Backend**: Python with FastAPI for REST API
- **Frontend**: Streamlit for web interface
- **Document Processing**: PyPDF2 (PDF), python-docx (DOCX)
- **Dependencies**: See `requirements.txt`

## Installation and Setup

### Prerequisites

1. **Install Ollama**:
   ```bash
   # On Linux/macOS
   curl -fsSL https://ollama.ai/install.sh | sh
   
   # Or visit https://ollama.ai for other installation methods
   ```

2. **Start Ollama service**:
   ```bash
   ollama serve
   ```

3. **Pull Mistral 7B model**:
   ```bash
   ollama pull mistral:7b
   ```

### Install LegalEase

1. **Clone or download the project files**

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify setup**:
   ```bash
   python main.py --help
   ```

## Usage

### Command Line Interface

Process a document:
```bash
python main.py sample_terms_of_service.txt
```

With interactive Q&A:
```bash
python main.py document.pdf --interactive
```

Save analysis to file:
```bash
python main.py contract.docx --output analysis.txt
```

### Web Interface (Streamlit)

Launch the web interface:
```bash
streamlit run frontend.py
```

Then open your browser to `http://localhost:8501`

### REST API

Start the API server:
```bash
python api.py
```

The API will be available at `http://localhost:8000`

#### API Endpoints:

- `GET /status` - Check model status
- `POST /upload` - Upload and process document
- `POST /question` - Ask questions about the document
- `GET /document/stats` - Get document statistics
- `DELETE /document` - Clear document from memory

## Project Structure

```
LegalEase/
├── requirements.txt           # Python dependencies
├── main.py                   # CLI interface
├── frontend.py               # Streamlit web interface  
├── api.py                    # FastAPI REST API
├── explainer.py              # Main document explainer
├── document_parser.py        # Document parsing logic
├── llm_interface.py          # Ollama/Mistral interface
├── sample_terms_of_service.txt  # Example legal document
└── README.md                 # This file
```

## Example Usage

Here's what LegalEase does with a sample Terms of Service:

**Input**: Complex legal clause about liability limitations

**Output**: 
"This section says the company is not responsible if their website causes you to lose data, money, or affects your business. Even if they knew problems could happen, they won't pay for damages. However, this protection might not apply in all states or countries."

## System Requirements

- **RAM**: 8-16 GB recommended (Mistral 7B needs ~4GB)
- **Storage**: ~4GB for the model + application files
- **OS**: Linux, macOS, or Windows with Ollama support
- **Python**: 3.8 or higher

## Limitations

- Processing time depends on document length and hardware
- Mistral 7B model requires significant RAM
- Very long documents may need to be processed in chunks
- Legal accuracy depends on model training - always verify important interpretations

## Privacy and Security

- **No internet required** once model is downloaded
- **No data transmission** to external servers
- **Local processing only** - documents never leave your computer
- **No logging** of sensitive document content

## Troubleshooting

### Model Issues
- Ensure Ollama is running: `ollama serve`
- Check model is pulled: `ollama list`
- Restart Ollama service if needed

### Performance Issues
- Reduce document size for faster processing
- Close other applications to free up RAM
- Consider using smaller text chunks for very long documents

### File Format Issues
- Ensure PDF files are text-based (not scanned images)
- Try converting DOCX to TXT if parsing fails
- Check file encoding for TXT files

## Contributing

This is a complete, standalone implementation. For enhancements:

1. Fork the project
2. Create feature branches
3. Add comprehensive tests
4. Submit pull requests

## License

Open source - modify and distribute freely. No warranty provided.

## Support

For issues:
1. Check Ollama installation and model availability
2. Verify Python dependencies are installed
3. Review log output for specific error details
4. Ensure sufficient system resources (RAM/disk)

This tool is designed for educational and personal use. Always consult qualified legal professionals for important legal matters.
