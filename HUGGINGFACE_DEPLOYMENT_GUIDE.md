# 🚀 Hugging Face Deployment Guide

This guide will walk you through deploying your Text-to-SQL application on Hugging Face Spaces using Streamlit.

## 📋 Prerequisites

1. A Hugging Face account (create one at https://huggingface.co/join)
2. Your Google Gemini API key
3. All project files ready

## 🎯 Step-by-Step Deployment

### Step 1: Prepare Your Repository

Make sure you have these files in your project root:

```
Text-to-SQL-LLM-Google-Gemini-main/
├── app.py or app_enhanced.py (main Streamlit file)
├── requirements.txt
├── .streamlit/
│   └── config.toml
├── modules/
│   ├── __init__.py
│   ├── rag_system.py
│   ├── query_optimizer.py
│   ├── security_validator.py
│   ├── sql_agent.py
│   ├── multimodal_interface.py
│   └── caching.py
├── databases/
│   ├── setup_databases.py
│   ├── student.db
│   ├── customer.db
│   ├── products.db
│   └── orders.db
└── README.md
```

### Step 2: Create a New Hugging Face Space

1. Go to https://huggingface.co/spaces
2. Click **"Create new Space"**
3. Fill in the details:
   - **Space name**: `text-to-sql-gemini` (or your preferred name)
   - **License**: Choose appropriate license (MIT recommended)
   - **SDK**: Select **Streamlit**
   - **Hardware**: Start with **CPU basic** (free tier)
   - **Visibility**: Choose Public or Private

4. Click **"Create Space"**

### Step 3: Upload Files via Git

#### Option A: Using Git (Recommended)

```bash
# Navigate to your project directory
cd /home/mandar/data-storage/vimal_k/genai/Text-to-SQL-LLM-Google-Gemini-main/Text-to-SQL-LLM-Google-Gemini-main/

# Initialize git if not already done
git init

# Add Hugging Face remote (replace USERNAME and SPACENAME)
git remote add space https://huggingface.co/spaces/USERNAME/SPACENAME

# Add all files
git add .

# Commit
git commit -m "Initial deployment"

# Push to Hugging Face
git push --force space main
```

**Note**: You'll need to authenticate with your Hugging Face token:
- Username: Your HF username
- Password: Your HF token (get it from https://huggingface.co/settings/tokens)

#### Option B: Using Web Interface

1. Go to your Space page on Hugging Face
2. Click on **"Files"** tab
3. Click **"Add file"** → **"Upload files"**
4. Upload all your project files maintaining the folder structure
5. Make sure to upload:
   - Main app file (`app.py` or `app_enhanced.py`)
   - `requirements.txt`
   - `.streamlit/config.toml`
   - All `modules/` folder contents
   - All `databases/` folder contents

### Step 4: Configure the Space

#### 4.1 Choose Main App File

If you're using `app_enhanced.py` instead of `app.py`, create a file called `app.py` that imports from `app_enhanced.py`:

```python
# app.py
from app_enhanced import *
```

Or rename `app_enhanced.py` to `app.py`

Alternatively, you can specify the app file in `.streamlit/config.toml` or use the Space settings.

#### 4.2 Set Up Secrets

1. Go to your Space page
2. Click on **"Settings"** tab
3. Scroll down to **"Repository secrets"**
4. Click **"Add a secret"**
5. Add the following secret:
   - **Name**: `GOOGLE_API_KEY`
   - **Value**: Your Google Gemini API key (e.g., `AIzaSyBHqAbDNfSB-BsQGu6TGH6b-4YAhPDJ6wc`)
6. Click **"Add secret"**

⚠️ **Important**: Never commit API keys to your repository. Always use secrets!

### Step 5: Initialize Databases

Your databases need to be created on the first run. Two options:

#### Option 1: Include Pre-built Databases
- Upload your existing `.db` files from `databases/` folder
- They'll be included in the Space

#### Option 2: Auto-create on Startup
Add this to your main app file at the top:

```python
import os

# Auto-create databases if they don't exist
if not os.path.exists("databases/student.db"):
    from databases.setup_databases import create_all_databases
    create_all_databases()
```

### Step 6: Deploy and Test

1. After pushing files and setting secrets, Hugging Face will automatically:
   - Install dependencies from `requirements.txt`
   - Start your Streamlit app
   - Assign a URL like: `https://huggingface.co/spaces/USERNAME/SPACENAME`

2. Wait for the build to complete (usually 2-5 minutes)

3. Check the **"Logs"** tab for any errors

4. Once status shows "Running", click on **"App"** tab to view your application

### Step 7: Verify Deployment

Test these features:
- ✅ Query Generator tab works
- ✅ Visualizations generate charts
- ✅ Agent Mode executes complex queries
- ✅ File upload works
- ✅ Security validation functions
- ✅ Analytics shows data

## 🔧 Troubleshooting

### Issue: "Module not found" errors
**Solution**: Check that all module files are uploaded and paths are correct

### Issue: "Database not found" errors
**Solution**: 
- Ensure `databases/` folder is uploaded
- Check that database files exist or are created on startup
- Verify file paths in code use relative paths

### Issue: "API Key not configured" error
**Solution**: 
- Go to Space Settings → Repository Secrets
- Verify `GOOGLE_API_KEY` is added
- Restart the Space (Settings → Factory reboot)

### Issue: App won't start
**Solution**: 
- Check the **Logs** tab for detailed errors
- Ensure `requirements.txt` has all dependencies
- Verify Python version compatibility (3.8+)
- Check file naming (must be `app.py` or configured correctly)

### Issue: Out of memory
**Solution**: 
- Upgrade to higher hardware tier (Settings → Hardware)
- Optimize caching and reduce memory usage
- Consider using Hugging Face's persistent storage

## 📝 Configuration Files Explained

### requirements.txt
```txt
streamlit>=1.28.0
google-generativeai>=0.3.0
python-dotenv>=1.0.0
pandas>=2.0.0
numpy>=1.24.0
plotly>=5.17.0
openpyxl>=3.1.0
xlrd>=2.0.0
```

### .streamlit/config.toml
```toml
[theme]
primaryColor="#FF4B4B"
backgroundColor="#FFFFFF"
secondaryBackgroundColor="#F0F2F6"
textColor="#262730"
font="sans serif"

[server]
headless = true
port = 7860
enableCORS = false
enableXsrfProtection = true

[browser]
gatherUsageStats = false
```

## 🎨 Customizing Your Space

### Update README.md
Create a nice README for your Space visitors:

```markdown
---
title: Text-to-SQL with Google Gemini
emoji: 🤖
colorFrom: blue
colorTo: purple
sdk: streamlit
sdk_version: "1.28.0"
app_file: app.py
pinned: false
---

# Text-to-SQL System

Convert natural language questions to SQL queries using Google Gemini AI.

## Features
- 🎯 RAG-based database selection
- 🤖 Self-correcting AI agent
- 🔒 Security validation
- 📊 Smart visualizations
- ⚡ Intelligent caching

## Usage
1. Enter your question in natural language
2. Select visualization type
3. View results and insights
```

### Add Thumbnail
- Add a `thumbnail.png` or `thumbnail.jpg` (1200x630px recommended)
- It will appear as preview when sharing your Space

## 🔒 Security Best Practices

1. **Never commit API keys** - Always use Secrets
2. **Enable XSRF protection** - Already configured in `config.toml`
3. **Validate user inputs** - Security validator module handles this
4. **Use read-only database operations** when possible
5. **Monitor usage** - Check Space logs regularly

## 📊 Monitoring and Analytics

### View Logs
- Go to your Space → **Logs** tab
- Monitor real-time application logs
- Check for errors and performance issues

### Track Usage
- Hugging Face provides basic analytics
- Can add custom analytics (Google Analytics, etc.)

### Update Application
```bash
# Make changes locally
git add .
git commit -m "Update features"
git push space main
```

The Space will automatically rebuild and redeploy.

## 🚀 Upgrading Your Space

### Free Tier → Paid Tier
- More compute resources
- Faster response times
- Better for production use

### Enable Persistent Storage
- For larger databases
- Preserve user uploads
- Cache persistence across restarts

### Custom Domains
- Available for Pro users
- Point your own domain to the Space

## 📚 Additional Resources

- [Hugging Face Spaces Documentation](https://huggingface.co/docs/hub/spaces)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Google Gemini API Documentation](https://ai.google.dev/docs)

## 🎉 Your Space is Live!

Once deployed, share your Space:
- **URL**: `https://huggingface.co/spaces/USERNAME/SPACENAME`
- Share on social media
- Embed in your portfolio
- Add to your resume/CV

---

**Need help?** Check Hugging Face community forums or Discord channel.
