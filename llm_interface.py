import subprocess
import json
import logging
from typing import Optional, Dict, Any


class OllamaInterface:
    """Interface for communicating with Ollama-hosted Mistral 7B model."""
    
    def __init__(self, model_name: str = "mistral:7b"):
        self.model_name = model_name
        self.logger = logging.getLogger(__name__)
        
    def check_ollama_status(self) -> bool:
        """Check if Ollama is running and model is available."""
        try:
            result = subprocess.run(
                ["ollama", "list"], 
                capture_output=True, 
                text=True, 
                timeout=10
            )
            return self.model_name in result.stdout
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return False
    
    def pull_model(self) -> bool:
        """Pull the Mistral 7B model if not available."""
        try:
            self.logger.info(f"Pulling {self.model_name} model...")
            result = subprocess.run(
                ["ollama", "pull", self.model_name],
                capture_output=True,
                text=True,
                timeout=600  # 10 minutes timeout
            )
            return result.returncode == 0
        except subprocess.TimeoutExpired:
            self.logger.error("Model pull timed out")
            return False
        except FileNotFoundError:
            self.logger.error("Ollama not found. Please install Ollama first.")
            return False
    
    def generate_response(self, prompt: str, max_tokens: int = 1000) -> Optional[str]:
        """Generate response using Mistral 7B via Ollama."""
        try:
            # Prepare the request payload
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "num_predict": max_tokens,
                    "temperature": 0.3,
                    "top_p": 0.9
                }
            }
            
            # Use subprocess to call ollama generate
            result = subprocess.run(
                ["ollama", "generate", self.model_name, prompt],
                capture_output=True,
                text=True,
                timeout=120  # 2 minutes timeout
            )
            
            if result.returncode == 0:
                return result.stdout.strip()
            else:
                self.logger.error(f"Ollama error: {result.stderr}")
                return None
                
        except subprocess.TimeoutExpired:
            self.logger.error("Generation request timed out")
            return None
        except Exception as e:
            self.logger.error(f"Error generating response: {str(e)}")
            return None
    
    def initialize(self) -> bool:
        """Initialize the LLM interface by checking and pulling model if needed."""
        if not self.check_ollama_status():
            self.logger.info("Model not found, attempting to pull...")
            if not self.pull_model():
                return False
        
        self.logger.info("Mistral 7B model ready")
        return True


class PromptTemplates:
    """Templates for different types of legal document processing."""
    
    SUMMARIZATION_PROMPT = """
You are a legal expert helping ordinary people understand legal documents. 
Your task is to explain the following legal text in simple, plain English.

IMPORTANT RULES:
- Use simple, everyday language
- Avoid legal jargon
- Explain what this means for the reader in practical terms
- Keep explanations concise but complete
- If there are important rights, obligations, or risks, highlight them clearly

Legal text to explain:
{legal_text}

Plain English explanation:
"""
    
    SECTION_ANALYSIS_PROMPT = """
You are analyzing a legal document section. Break down this text and explain:
1. What this section is about (main purpose)
2. Key rights or obligations it creates
3. Any important deadlines, fees, or consequences
4. What the reader should know or do about this

Legal section:
{section_text}

Analysis:
"""
    
    QA_PROMPT = """
You are answering questions about a legal document. Use the provided context to give accurate, helpful answers in plain English.

Document context:
{context}

User question: {question}

Answer (in simple terms):
"""
    
    CLAUSE_IDENTIFIER_PROMPT = """
Identify and categorize the type of legal clause this is. Common types include:
- Terms of service
- Privacy policy
- Liability/disclaimer
- Payment terms
- Cancellation/termination
- User obligations
- Company rights
- Data handling
- Other

Legal text:
{clause_text}

Clause type and brief description:
"""
