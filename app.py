import os
import json
import time
import requests
from datetime import datetime
from flask import Flask, request, jsonify
from github import Github
import google.generativeai as genai
from dotenv import load_dotenv
load_dotenv()
app = Flask(__name__)

# Configuration - Set these as environment variables
GITHUB_TOKEN = os.getenv('GITHUB_TOKEN')
GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')
YOUR_SECRET = os.getenv('YOUR_SECRET')
YOUR_EMAIL = os.getenv('YOUR_EMAIL')
GITHUB_USERNAME = os.getenv('GITHUB_USERNAME')

# Initialize clients
github_client = Github(GITHUB_TOKEN)
genai.configure(api_key=GOOGLE_API_KEY)

def verify_secret(provided_secret):
    """Verify the secret matches"""
    return provided_secret == YOUR_SECRET

def generate_app_with_llm(brief, checks, attachments):
    """Use Google Gemini to generate the application code"""
    
    # Prepare attachment information
    attachment_info = ""
    if attachments:
        attachment_info = "\n\nAttachments:\n"
        for att in attachments:
            attachment_info += f"- {att['name']}: {att['url'][:100]}...\n"
    
    prompt = f"""Create a complete single-page HTML application based on this brief:

Brief: {brief}

Requirements/Checks:
{chr(10).join(f"- {check}" for check in checks)}
{attachment_info}

Generate a complete, production-ready HTML file that:
1. Is a single self-contained HTML file with inline CSS and JavaScript
2. Uses CDN links for any external libraries (Bootstrap, marked.js, highlight.js, etc.)
3. Implements ALL functionality described in the brief
4. Passes all the checks mentioned
5. Has clean, well-commented code
6. Is visually appealing with proper styling
7. Handles errors gracefully
8. Uses modern JavaScript (ES6+)

IMPORTANT: 
- Return ONLY the HTML code, no explanations
- Make it complete and functional
- Include all necessary script tags and CDN links
- Handle attachments by embedding data URIs where needed
"""

    # CHANGE THIS LINE:
    model = genai.GenerativeModel('models/gemini-2.5-flash')  # Changed from 'gemini-1.5-flash'
    response = model.generate_content(prompt)
    
    # Extract HTML from response
    html_content = response.text
    
    # Clean up markdown code blocks if present
    if '```html' in html_content:
        html_content = html_content.split('```html')[1].split('```')[0].strip()
    elif '```' in html_content:
        html_content = html_content.split('```')[1].split('```')[0].strip()
    
    return html_content

def generate_readme(brief, checks, repo_name, task):
    """Generate a professional README.md"""
    
    readme = f"""# {repo_name}

## Overview
This project implements a solution for the following task: {task}

**Brief:** {brief}

## Features
"""
    for i, check in enumerate(checks, 1):
        readme += f"{i}. {check}\n"
    
    readme += """
## Setup
This is a static HTML application that requires no build steps.

### Local Development
1. Clone this repository
2. Open `index.html` in a web browser
3. The application will run directly in your browser

### Deployment
This application is deployed on GitHub Pages and accessible at the URL specified in this repository.

## Usage
Simply open the deployed page or the `index.html` file. The application is fully self-contained and includes all necessary dependencies via CDN.

## Code Explanation

### Structure
- **index.html**: Main application file containing HTML, CSS, and JavaScript
- **README.md**: This documentation file
- **LICENSE**: MIT License file

### Implementation Details
The application is built as a single-page application (SPA) using vanilla JavaScript and modern web APIs. All external libraries are loaded from CDN for reliability and performance.

### Key Components
1. **UI Layer**: Responsive interface built with modern CSS
2. **Business Logic**: JavaScript handling data processing and user interactions
3. **Data Handling**: Processing of embedded data or external sources as required

## License
This project is licensed under the MIT License - see the LICENSE file for details.

## Author
Generated as part of the LLM Code Deployment project.

## Acknowledgments
- Built with assistance from Google Gemini AI
- Deployed on GitHub Pages
"""
    return readme

def create_github_repo(task, html_content, readme_content):
    """Create GitHub repository with all required files"""
    
    # Generate unique repo name
    repo_name = f"{task}"
    
    try:
        # Get authenticated user
        user = github_client.get_user()
        
        # Create repository
        repo = user.create_repo(
            name=repo_name,
            description=f"LLM Code Deployment Project - {task}",
            private=False,
            auto_init=False
        )
        
        print(f"Repository created: {repo.html_url}")
        
        # MIT License content
        mit_license = """MIT License

Copyright (c) 2025

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
        
        # Create files in repository
        repo.create_file("index.html", "Initial commit: Add index.html", html_content)
        repo.create_file("README.md", "Add README.md", readme_content)
        repo.create_file("LICENSE", "Add MIT LICENSE", mit_license)
        
        print("Files created successfully")
        
        # Wait a moment for GitHub to process the commits
        time.sleep(2)
        
        # Enable GitHub Pages using multiple methods
        pages_enabled = False
        
        # Method 1: Try the API method
        try:
            repo.create_pages_site(source={"branch": "main", "path": "/"})
            print("✅ GitHub Pages enabled via API")
            pages_enabled = True
        except Exception as e:
            print(f"Method 1 failed: {e}")
        
        # Method 2: Try using repo.edit
        if not pages_enabled:
            try:
                # Use GitHub REST API directly
                import requests
                headers = {
                    "Authorization": f"token {GITHUB_TOKEN}",
                    "Accept": "application/vnd.github.v3+json"
                }
                pages_url = f"https://api.github.com/repos/{GITHUB_USERNAME}/{repo_name}/pages"
                payload = {
                    "source": {
                        "branch": "main",
                        "path": "/"
                    }
                }
                response = requests.post(pages_url, json=payload, headers=headers)
                if response.status_code in [201, 200]:
                    print("✅ GitHub Pages enabled via REST API")
                    pages_enabled = True
                else:
                    print(f"Method 2 failed: {response.status_code} - {response.text}")
            except Exception as e:
                print(f"Method 2 exception: {e}")
        
        # Method 3: Try with branch check
        if not pages_enabled:
            try:
                # Check if main branch exists
                branches = [branch.name for branch in repo.get_branches()]
                print(f"Available branches: {branches}")
                
                if 'main' in branches:
                    branch_name = 'main'
                elif 'master' in branches:
                    branch_name = 'master'
                else:
                    branch_name = branches[0] if branches else 'main'
                
                # Try creating pages with the correct branch
                repo.create_pages_site(source={"branch": branch_name, "path": "/"})
                print(f"✅ GitHub Pages enabled on {branch_name} branch")
                pages_enabled = True
            except Exception as e:
                print(f"Method 3 failed: {e}")
        
        if not pages_enabled:
            print("⚠️ GitHub Pages could not be auto-enabled. Enable manually in repo Settings → Pages")
        
        # Get commit SHA
        commits = repo.get_commits()
        commit_sha = commits[0].sha
        
        # Construct pages URL
        pages_url = f"https://{GITHUB_USERNAME}.github.io/{repo_name}/"
        
        print(f"✅ Repository setup complete!")
        print(f"   Repo URL: {repo.html_url}")
        print(f"   Pages URL: {pages_url} (may take 2-3 minutes to activate)")
        
        return {
            "repo_url": repo.html_url,
            "commit_sha": commit_sha,
            "pages_url": pages_url,
            "repo": repo
        }
        
    except Exception as e:
        print(f"Error creating repository: {e}")
        raise
    
def update_github_repo(task, html_content, readme_content, round_num):
    """Update existing GitHub repository"""
    
    repo_name = f"{task}"
    
    try:
        user = github_client.get_user()
        repo = user.get_repo(repo_name)
        
        # Update index.html
        contents = repo.get_contents("index.html")
        repo.update_file(
            contents.path,
            f"Round {round_num}: Update index.html",
            html_content,
            contents.sha
        )
        
        # Update README.md
        contents = repo.get_contents("README.md")
        repo.update_file(
            contents.path,
            f"Round {round_num}: Update README.md",
            readme_content,
            contents.sha
        )
        
        # Get latest commit SHA
        commits = repo.get_commits()
        commit_sha = commits[0].sha
        
        pages_url = f"https://{GITHUB_USERNAME}.github.io/{repo_name}/"
        
        return {
            "repo_url": repo.html_url,
            "commit_sha": commit_sha,
            "pages_url": pages_url
        }
        
    except Exception as e:
        print(f"Error updating repository: {e}")
        raise

def submit_to_evaluation(evaluation_url, payload, max_retries=5):
    """Submit to evaluation URL with exponential backoff"""
    
    for attempt in range(max_retries):
        try:
            response = requests.post(
                evaluation_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            
            if response.status_code == 200:
                print(f"Successfully submitted to evaluation API")
                return True
            else:
                print(f"Evaluation API returned status {response.status_code}")
                
        except Exception as e:
            print(f"Error submitting to evaluation API (attempt {attempt + 1}): {e}")
        
        if attempt < max_retries - 1:
            delay = 2 ** attempt  # Exponential backoff: 1, 2, 4, 8, 16 seconds
            print(f"Retrying in {delay} seconds...")
            time.sleep(delay)
    
    return False

@app.route('/api/deploy', methods=['POST'])
def deploy_endpoint():
    """Main API endpoint for receiving deployment requests"""
    
    try:
        data = request.get_json()
        
        # Verify required fields
        required_fields = ['email', 'secret', 'task', 'round', 'nonce', 'brief', 'checks', 'evaluation_url']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        # Verify secret
        if not verify_secret(data['secret']):
            return jsonify({"error": "Invalid secret"}), 403
        
        # Verify email
        if data['email'] != YOUR_EMAIL:
            return jsonify({"error": "Email mismatch"}), 403
        
        print(f"Processing request - Task: {data['task']}, Round: {data['round']}")
        
        # Extract data
        brief = data['brief']
        checks = data['checks']
        attachments = data.get('attachments', [])
        task = data['task']
        round_num = data['round']
        
        # Generate application code
        print("Generating application code with Google Gemini...")
        html_content = generate_app_with_llm(brief, checks, attachments)
        
        # Generate README
        print("Generating README...")
        readme_content = generate_readme(brief, checks, task, task)
        
        # Create or update repository
        if round_num == 1:
            print("Creating GitHub repository...")
            repo_info = create_github_repo(task, html_content, readme_content)
        else:
            print("Updating GitHub repository...")
            repo_info = update_github_repo(task, html_content, readme_content, round_num)
        
        # Prepare evaluation payload
        eval_payload = {
            "email": data['email'],
            "task": data['task'],
            "round": data['round'],
            "nonce": data['nonce'],
            "repo_url": repo_info['repo_url'],
            "commit_sha": repo_info['commit_sha'],
            "pages_url": repo_info['pages_url']
        }
        
        # Submit to evaluation API
        print("Submitting to evaluation API...")
        submit_to_evaluation(data['evaluation_url'], eval_payload)
        
        return jsonify({
            "status": "success",
            "message": "Application deployed successfully",
            "repo_url": repo_info['repo_url'],
            "pages_url": repo_info['pages_url']
        }), 200
        
    except Exception as e:
        print(f"Error processing request: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy"}), 200

if __name__ == '__main__':
    # Verify environment variables are set
    required_env_vars = ['GITHUB_TOKEN', 'GOOGLE_API_KEY', 'YOUR_SECRET', 'YOUR_EMAIL', 'GITHUB_USERNAME']
    missing_vars = [var for var in required_env_vars if not os.getenv(var)]
    
    if missing_vars:
        print(f"Error: Missing environment variables: {', '.join(missing_vars)}")
        exit(1)
    
    print("Starting LLM Code Deployment API with Google Gemini...")
    print(f"Email: {YOUR_EMAIL}")
    print(f"GitHub Username: {GITHUB_USERNAME}")
    app.run(host='0.0.0.0', port=5000, debug=False)