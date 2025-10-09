# LLM Code Deployment — Starter Agent

This repository is a starter implementation for the **LLM Code Deployment** course project.

## Features provided
- FastAPI endpoint `/api-endpoint` that accepts POST JSON task requests
- LLM-assisted minimal web app generation (example uses OpenAI)
- GitHub repo creation & push (via GitHub API + GitPython)
- GitHub Pages enabling
- Evaluation notification POST with exponential backoff
- Basic attachment (data URI) handling
- Simple safety check to prevent obvious tokens in generated files

## Quick start
1. Copy `.env.example` to `.env` and fill in `GITHUB_USERNAME`, `GITHUB_TOKEN`, `OPENAI_API_KEY`, and `SHARED_SECRET`.
2. Install Python deps:
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt