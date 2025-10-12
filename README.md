# LLM Code Deployment API

An automated code generation and deployment system that uses Google Gemini AI to generate web applications and deploy them to GitHub Pages.

## 🎯 Overview

This project implements an intelligent API that:
- **Receives** JSON deployment requests via REST API
- **Generates** complete HTML/CSS/JavaScript applications using Google Gemini AI
- **Creates** GitHub repositories automatically
- **Deploys** to GitHub Pages with MIT License and professional documentation
- **Handles** both initial builds (Round 1) and updates (Round 2)
- **Submits** results to evaluation endpoints with retry logic

Built for the **Tools in Data Science** course project at IIT Madras.

## 🏗️ Architecture

```
┌─────────────────┐
│  JSON Request   │
│  (via POST)     │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────┐
│   Flask API Endpoint        │
│   - Verify email & secret   │
│   - Parse request           │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│   Google Gemini AI          │
│   - Generate HTML code      │
│   - Create complete app     │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│   GitHub API Integration    │
│   - Create repository       │
│   - Commit files            │
│   - Enable GitHub Pages     │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│   Evaluation Submission     │
│   - POST repo details       │
│   - Exponential backoff     │
└─────────────────────────────┘
```

## 🚀 Features

- ✅ **Automated Code Generation**: Uses Google Gemini AI to generate production-ready code
- ✅ **GitHub Integration**: Automatic repository creation and management
- ✅ **GitHub Pages Deployment**: Instant live deployment with multiple fallback methods
- ✅ **Security**: Email and secret verification for authentication
- ✅ **Retry Logic**: Exponential backoff for evaluation API submissions
- ✅ **Round Support**: Handles both initial builds and iterative updates
- ✅ **Professional Output**: Auto-generates README.md and MIT LICENSE
- ✅ **Error Handling**: Comprehensive error handling and logging

## 📋 Prerequisites

Before running this project, you need:

1. **Python 3.11 or higher**
2. **GitHub Account** with Personal Access Token
3. **Google Gemini API Key** (free tier available)
4. **Git** installed on your system

## 🔧 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/hema2389/llm-deploy-api.git
cd llm-deploy-api
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Linux/Mac:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables

Create a `.env` file in the project root:

```bash
# GitHub Configuration
GITHUB_TOKEN=your_github_personal_access_token_here
GITHUB_USERNAME=your_github_username

# Google Gemini API Configuration
GOOGLE_API_KEY=your_google_api_key_here

# Your Configuration
YOUR_EMAIL=your_email@example.com
YOUR_SECRET=your_secret_password_here
```

**Important:** Never commit the `.env` file to Git. It's already in `.gitignore`.

## 🔑 Getting API Keys

### GitHub Personal Access Token

1. Go to: https://github.com/settings/tokens
2. Click **"Generate new token (classic)"**
3. Name: `LLM Deploy API`
4. Expiration: `90 days` or `No expiration`
5. Select permissions:
   - ✅ `repo` (Full control of private repositories)
   - ✅ `workflow` (Update GitHub Action workflows)
6. Click **"Generate token"**
7. **Copy the token** (starts with `ghp_`)

### Google Gemini API Key

1. Go to: https://aistudio.google.com/app/apikey
2. Sign in with Google account
3. Click **"Create API key in new project"**
4. **Copy the key** (starts with `AIzaSy`)

**Note:** Google Gemini offers a generous free tier (60 requests/minute).

## 🏃 Running Locally

### Start the API Server

```bash
python app.py
```

You should see:
```
Starting LLM Code Deployment API with Google Gemini...
Email: your_email@example.com
GitHub Username: your_username
 * Running on http://127.0.0.1:5000
```

### Test the API

Open a new terminal and run:

```bash
python test_deployment.py http://localhost:5000
```

Enter your email and secret when prompted.

## 📡 API Endpoints

### POST /api/deploy

Main endpoint for receiving deployment requests.

**Request:**
```json
{
  "email": "student@example.com",
  "secret": "your_secret_password",
  "task": "sum-of-sales-a3f9d",
  "round": 1,
  "nonce": "550e8400-e29b-41d4-a716-446655440000",
  "brief": "Create a captcha solver that handles ?url=https://.../image.png",
  "checks": [
    "Repo has MIT license",
    "README.md is professional",
    "Page displays captcha image"
  ],
  "evaluation_url": "https://eval-api.com/notify",
  "attachments": [
    {
      "name": "sample.png",
      "url": "data:image/png;base64,iVBORw0KGgo..."
    }
  ]
}
```

**Response (Success - 200):**
```json
{
  "status": "success",
  "message": "Application deployed successfully",
  "repo_url": "https://github.com/username/sum-of-sales-a3f9d",
  "pages_url": "https://username.github.io/sum-of-sales-a3f9d/"
}
```

**Response (Error - 403):**
```json
{
  "error": "Invalid secret"
}
```

**Response (Error - 400):**
```json
{
  "error": "Missing required field: task"
}
```

### GET /health

Health check endpoint to verify API is running.

**Response:**
```json
{
  "status": "healthy"
}
```

## 🌐 Deployment

### Deploy to Railway (Recommended)

1. **Install Railway CLI:**
   ```bash
   npm i -g @railway/cli
   ```

2. **Login and Initialize:**
   ```bash
   railway login
   railway init
   ```

3. **Deploy:**
   ```bash
   railway up
   ```

4. **Add Environment Variables:**
   - Go to https://railway.app/
   - Select your project → Variables
   - Add all variables from your `.env` file

5. **Get Your URL:**
   - Railway provides: `https://your-app.railway.app`
   - Your API endpoint: `https://your-app.railway.app/api/deploy`

### Deploy to Render

1. Go to https://render.com/
2. Create new **Web Service**
3. Connect your GitHub repository
4. Configure:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn --bind 0.0.0.0:$PORT --timeout 300 app:app`
5. Add environment variables in dashboard
6. Click **Create Web Service**

### Deploy with Docker

```bash
# Build image
docker build -t llm-deploy-api .

# Run container
docker run -p 5000:5000 \
  -e GITHUB_TOKEN=your_token \
  -e GITHUB_USERNAME=your_username \
  -e GOOGLE_API_KEY=your_key \
  -e YOUR_EMAIL=your_email \
  -e YOUR_SECRET=your_secret \
  llm-deploy-api
```

## 🧪 Testing

### Run Complete Test Suite

```bash
python test_deployment.py http://localhost:5000
```

Or with credentials:

```bash
python test_deployment.py http://localhost:5000 your@email.com your_secret
```

### Test Production Deployment

```bash
python test_deployment.py https://your-app.railway.app
```

### Manual Testing with curl

**Health Check:**
```bash
curl http://localhost:5000/health
```

**Deployment Test:**
```bash
curl -X POST http://localhost:5000/api/deploy \
  -H "Content-Type: application/json" \
  -d '{
    "email": "your@email.com",
    "secret": "your_secret",
    "task": "test-task-001",
    "round": 1,
    "nonce": "test-nonce-123",
    "brief": "Create a simple Hello World page",
    "checks": ["Shows Hello World"],
    "evaluation_url": "https://httpbin.org/post",
    "attachments": []
  }'
```

## 📚 Project Structure

```
llm-deploy-api/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── test_deployment.py     # Testing script
├── check_models.py        # Gemini model verification
├── .env.example          # Environment variables template
├── .env                  # Your actual credentials (not in git)
├── .gitignore            # Git ignore rules
├── LICENSE               # MIT License
├── README.md             # This file
├── Dockerfile            # Docker configuration
├── Procfile              # Heroku deployment
└── railway.toml          # Railway deployment
```

## 🛠️ Technologies Used

| Technology | Purpose |
|------------|---------|
| **Flask** | Web framework for REST API |
| **Google Gemini AI** | Code generation (gemini-2.5-flash) |
| **PyGithub** | GitHub API integration |
| **GitHub Pages** | Static site hosting |
| **Gunicorn** | Production WSGI server |
| **Python Requests** | HTTP client for evaluation API |
| **python-dotenv** | Environment variable management |

## 🔒 Security

- ✅ Environment variables stored in `.env` (gitignored)
- ✅ Secret verification for all API requests
- ✅ Email validation to prevent unauthorized access
- ✅ No hardcoded credentials in source code
- ✅ GitHub tokens with minimal required permissions
- ✅ Input validation and error handling

## 📊 Example Use Cases

This API can generate various types of applications:

1. **Data Visualization Dashboard**
   - Parse CSV data
   - Display charts with Chart.js
   - Interactive filtering

2. **Markdown to HTML Converter**
   - Real-time markdown rendering
   - Syntax highlighting
   - Export functionality

3. **GitHub User Info Lookup**
   - Fetch user data from GitHub API
   - Display creation date and stats
   - Cache results in localStorage

4. **Form Processing App**
   - Handle form submissions
   - Validate input
   - Display results

## 🐛 Troubleshooting

### GitHub Pages Not Deploying

**Issue:** Pages URL returns 404

**Solution:**
1. Go to repo Settings → Pages
2. Select `main` branch, `/ (root)` folder
3. Click Save
4. Wait 2-3 minutes

### Invalid GitHub Token

**Issue:** `401 Bad credentials`

**Solution:**
1. Generate new token at https://github.com/settings/tokens
2. Ensure `repo` permission is checked
3. Update `GITHUB_TOKEN` in `.env`
4. Restart the app

### Gemini Model Not Found

**Issue:** `404 model not found`

**Solution:**
1. Run `python check_models.py` to see available models
2. Update model name in `app.py` (line 51)
3. Use `models/gemini-2.5-flash` or `models/gemini-2.5-pro`

### Connection Refused in Tests

**Issue:** Cannot connect to localhost:5000

**Solution:**
1. Ensure Flask app is running: `python app.py`
2. Check the correct port in test command
3. Verify firewall settings

## 📈 Performance

- **Code Generation Time:** 5-15 seconds (depends on Gemini API)
- **Repository Creation:** 2-5 seconds
- **Total Request Time:** 10-25 seconds
- **GitHub Pages Activation:** 2-5 minutes (automatic)

## 🤝 Contributing

This is a course project, but improvements are welcome:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👤 Author

**Hema Varshni Manivannan**
- GitHub: [@hema2389](https://github.com/hema2389)
- Email: hemavarshnimanivannan2389@gmail.com

## 🙏 Acknowledgments

- **IIT Madras** - Tools in Data Science course
- **Google Gemini AI** - For powerful code generation capabilities
- **GitHub** - For API and Pages hosting
- **Anthropic Claude** - For development assistance

## 📞 Support

For issues or questions:
1. Check the Troubleshooting section above
2. Review the project documentation
3. Open an issue on GitHub
4. Contact via email

---

**Built with ❤️ for IIT Madras Tools in Data Science Project**

Last Updated: October 2025
