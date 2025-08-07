#!/bin/bash

# LegalEase Setup Script
echo "LegalEase Setup Script"
echo "====================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is required but not installed."
    exit 1
fi

echo "✓ Python 3 found"

# Check if pip is installed
if ! command -v pip &> /dev/null; then
    echo "Error: pip is required but not installed."
    exit 1
fi

echo "✓ pip found"

# Install Python dependencies
echo "Installing Python dependencies..."
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✓ Python dependencies installed successfully"
else
    echo "✗ Failed to install Python dependencies"
    exit 1
fi

# Check if Ollama is installed
if ! command -v ollama &> /dev/null; then
    echo "⚠ Ollama not found. Installing Ollama..."
    curl -fsSL https://ollama.ai/install.sh | sh
    
    if [ $? -eq 0 ]; then
        echo "✓ Ollama installed successfully"
    else
        echo "✗ Failed to install Ollama"
        echo "Please install Ollama manually from https://ollama.ai"
        exit 1
    fi
else
    echo "✓ Ollama found"
fi

# Start Ollama service
echo "Starting Ollama service..."
ollama serve &
OLLAMA_PID=$!
sleep 5

# Pull Mistral 7B model
echo "Pulling Mistral 7B model (this may take a while)..."
ollama pull mistral:7b

if [ $? -eq 0 ]; then
    echo "✓ Mistral 7B model pulled successfully"
else
    echo "✗ Failed to pull Mistral 7B model"
    echo "You can try pulling it manually with: ollama pull mistral:7b"
fi

# Test the installation
echo "Testing LegalEase installation..."
python main.py --help > /dev/null 2>&1

if [ $? -eq 0 ]; then
    echo "✓ LegalEase CLI working"
else
    echo "✗ LegalEase CLI test failed"
fi

echo ""
echo "Setup complete! You can now use LegalEase:"
echo ""
echo "CLI: python main.py document.pdf"
echo "Web UI: streamlit run frontend.py"
echo "API: python api.py"
echo ""
echo "Try the sample document: python main.py sample_terms_of_service.txt"
