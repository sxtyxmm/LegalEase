Prompt Start

You are a full-stack AI software engineer tasked with building a complete, local, privacy-respecting legal document explainer named LegalEase.
Follow the CO-STAR framework strictly. This project must use Mistral 7B with prompt-based summarization.
Do not use any emojis or icons in your output.

C — Context
The user needs a local-first tool to read and explain legal documents such as contracts, privacy policies, and terms of service. The tool must:

Accept .pdf, .docx, .txt files

Parse and extract text from the documents

Break the text into logical sections or clauses

Summarize or explain each clause in plain English

Allow users to ask questions about the document (Q&A)

Run entirely offline using an open-source model (no internet, no APIs)

Use the Mistral 7B model via Ollama for inference. The system must be able to run on a personal computer using 8–16 GB RAM.

O — Objective
Build LegalEase completely from scratch. Deliverables must include:

Document parsing (PDF, DOCX, TXT)

Sectioning logic (paragraphs, clauses, or custom chunking)

Prompt-based summarization using local Mistral 7B

Optional Q&A using context window and summarization prompt

A simple and functional front-end UI (Streamlit or React)

A backend interface for LLM calls (Flask or FastAPI)

A lightweight installer or instructions to run locally

Use Mistral 7B pulled via Ollama and interacted with through subprocess or API call (if exposed locally).

S — Style
Write modular, maintainable Python code

Use clear variable and function names

Follow PEP8 standards

Avoid cloud services or proprietary packages

Use only open-source libraries

Include inline and file-level documentation

T — Tone
The project must reflect:

Simplicity over complexity

Full data privacy and offline functionality

User-centric design

No overengineering

A bias toward clarity and transparency

A — Audience
This project will be used by:

Individuals with no legal background who need to understand legal documents

Lawyers or legal aid workers simplifying clauses for clients

Developers looking for a boilerplate legal NLP application

Privacy-focused users who avoid cloud-based AI tools

Assume some users are non-technical. The tool must be easy to install and use.

R — Response Format
Produce the following as output:

High-level architecture overview (in text form)

Project folder structure

Technology stack and justification

Python package dependency list (requirements.txt)

Document parsing and chunking logic

Prompt template used for summarization via Mistral 7B

LLM integration logic using Ollama (including model loading and calling)

Sample files:

llm_interface.py

document_parser.py

explainer.py

main.py (app entry point)

Optional: frontend.py (Streamlit interface)

Example legal input and its plain English output

Instructions to set up, run, and use the tool locally

Optional: CLI and/or minimal GUI to select a document and view explanations

Do not include emojis or any visual icons anywhere.
Make the output clean, copyable, and ready for execution by a developer.

Prompt End