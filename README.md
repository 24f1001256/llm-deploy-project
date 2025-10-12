# LLM Code Deployment API

Automated code generation and deployment system using Google Gemini AI and GitHub API.

## Overview

This API automatically:
- Receives JSON deployment requests
- Generates web applications using Gemini AI
- Creates GitHub repositories
- Deploys to GitHub Pages
- Handles updates and revisions

## Setup Instructions

### Prerequisites

- Python 3.11+
- GitHub Personal Access Token
- Google Gemini API Key

### Installation

1. Clone the repository:
```bash
   git clone https://github.com/hema2389/llm-deploy-api.git
   cd llm-deploy-api
2. Create virtual environment:
    python -m venv venv
    source venv/bin/activate  # Windows: venv\Scripts\activate
3. Install dependencies:
    pip install -r requirements.txt
4. Create .env file:
    GITHUB_TOKEN=your_github_token_here
    GITHUB_USERNAME=your_github_username
    GOOGLE_API_KEY=your_google_api_key
    YOUR_EMAIL=your_email@example.com
    YOUR_SECRET=your_secret_password
5. Run locally:
    python app.py
6. Test:
    python test_deployment.py http://localhost:5000


Save this as `README.md` in your project root.

---

### 3. **Deploy to Railway RIGHT NOW**
```bash
# Install Railway CLI
npm i -g @railway/cli

# Login
railway login

# Deploy
cd /mnt/d/SSN/IITM/TDS/PROJECT-1/Claude_version
railway init
railway up
