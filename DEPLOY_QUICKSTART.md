# 🚀 Quick Start: Deploy to Hugging Face

## Option 1: Automated Script (Recommended)

```bash
cd /home/mandar/data-storage/vimal_k/genai/Text-to-SQL-LLM-Google-Gemini-main/Text-to-SQL-LLM-Google-Gemini-main/
./deploy_to_hf.sh
```

Follow the prompts to enter your Hugging Face username and space name.

## Option 2: Manual Deployment

### Step 1: Create Hugging Face Space
1. Go to https://huggingface.co/new-space
2. Enter Space name (e.g., `text-to-sql-gemini`)
3. Select SDK: **Streamlit**
4. Click "Create Space"

### Step 2: Push Your Code

```bash
cd /home/mandar/data-storage/vimal_k/genai/Text-to-SQL-LLM-Google-Gemini-main/Text-to-SQL-LLM-Google-Gemini-main/

# Initialize git
git init

# Add Hugging Face remote (replace USERNAME and SPACENAME)
git remote add space https://huggingface.co/spaces/USERNAME/SPACENAME

# Add all files
git add .

# Commit
git commit -m "Initial deployment"

# Push (you'll need your HF token as password)
git push --force space main
```

### Step 3: Set API Key Secret

1. Go to your Space: `https://huggingface.co/spaces/USERNAME/SPACENAME`
2. Click **Settings** tab
3. Scroll to **Repository secrets**
4. Add secret:
   - Name: `GOOGLE_API_KEY`
   - Value: `AIzaSyBHqAbDNfSB-BsQGu6TGH6b-4YAhPDJ6wc`
5. Click **Add secret**

### Step 4: Wait for Build

- The Space will automatically build (2-5 minutes)
- Check the **Logs** tab for progress
- Once complete, your app will be live!

## 📝 Important Files

All required files are ready:
- ✅ `requirements.txt` - Python dependencies
- ✅ `.streamlit/config.toml` - Streamlit configuration
- ✅ `app_enhanced.py` - Main application (updated for HF)
- ✅ `app.py` - Basic version (updated for HF)
- ✅ `README_HF.md` - Hugging Face README
- ✅ All modules and databases included

## 🎯 Choose Your Main App

You can deploy either:
- `app_enhanced.py` - Full-featured version with 6 tabs
- `app.py` - Basic version

To specify which one:
1. Rename your chosen file to `app.py`, OR
2. Update `README_HF.md` front matter: `app_file: app_enhanced.py`

## 🔐 Getting Hugging Face Token

1. Go to https://huggingface.co/settings/tokens
2. Click "New token"
3. Give it a name (e.g., "spaces-deploy")
4. Select "write" access
5. Copy the token (use as password when pushing)

## 📍 Your Space URL

After deployment: `https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACENAME`

## 🐛 Troubleshooting

### "Authentication failed"
- Use your HF username (not email)
- Use HF token as password (not your account password)

### "No module named 'modules'"
- Ensure all `modules/` files are committed
- Check that `sys.path.append` is in your main app file

### "Database not found"
- Ensure all `.db` files in `databases/` folder are committed
- Check file paths use relative paths

### App not starting
- Check the **Logs** tab for errors
- Verify `requirements.txt` has all dependencies
- Ensure API key secret is set correctly

## 📊 After Deployment

1. **Test all features** - Go through each tab
2. **Check logs** - Monitor for errors
3. **Share your Space** - Add to your resume/portfolio
4. **Monitor usage** - Check analytics in Space settings

---

Need detailed guide? See [HUGGINGFACE_DEPLOYMENT_GUIDE.md](./HUGGINGFACE_DEPLOYMENT_GUIDE.md)
