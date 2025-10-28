#!/bin/bash

# Hugging Face Deployment Script
# This script helps you quickly deploy to Hugging Face Spaces

echo "🚀 Hugging Face Spaces Deployment Script"
echo "=========================================="
echo ""

# Check if git is initialized
if [ ! -d .git ]; then
    echo "📁 Initializing git repository..."
    git init
    echo "✅ Git initialized"
else
    echo "✅ Git already initialized"
fi

# Ask for Hugging Face username and space name
read -p "Enter your Hugging Face username: " HF_USERNAME
read -p "Enter your Space name (e.g., text-to-sql-gemini): " SPACE_NAME

# Set Hugging Face remote
echo ""
echo "🔗 Adding Hugging Face remote..."
SPACE_URL="https://huggingface.co/spaces/$HF_USERNAME/$SPACE_NAME"

# Remove existing space remote if it exists
git remote remove space 2>/dev/null

# Add new remote
git remote add space $SPACE_URL
echo "✅ Remote added: $SPACE_URL"

# Show current files
echo ""
echo "📋 Files to be deployed:"
git add .
git status

# Ask for confirmation
echo ""
read -p "Do you want to continue with deployment? (y/n): " CONFIRM

if [ "$CONFIRM" != "y" ] && [ "$CONFIRM" != "Y" ]; then
    echo "❌ Deployment cancelled"
    exit 0
fi

# Commit changes
echo ""
echo "💾 Committing changes..."
git add .
git commit -m "Deploy to Hugging Face Spaces"
echo "✅ Changes committed"

# Check current branch and create main if needed
CURRENT_BRANCH=$(git branch --show-current)
if [ "$CURRENT_BRANCH" != "main" ]; then
    echo ""
    echo "📌 Current branch: $CURRENT_BRANCH"
    echo "🔄 Creating/switching to main branch..."
    git branch -M main
    echo "✅ Switched to main branch"
fi

# Push to Hugging Face
echo ""
echo "🚀 Pushing to Hugging Face Spaces..."
echo "⚠️  You will be prompted for credentials:"
echo "    Username: $HF_USERNAME"
echo "    Password: Your Hugging Face token (get from https://huggingface.co/settings/tokens)"
echo ""

git push --force space main

# Check if push was successful
if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Push successful!"
else
    echo ""
    echo "❌ Push failed! Troubleshooting tips:"
    echo "   1. Check your Hugging Face token has 'write' permissions"
    echo "   2. Ensure Space exists: $SPACE_URL"
    echo "   3. Verify credentials are correct"
    echo ""
    echo "🔧 Alternative: Try manual push with authentication:"
    echo "   git push https://YOUR_USERNAME:YOUR_TOKEN@huggingface.co/spaces/$HF_USERNAME/$SPACE_NAME main"
    exit 1
fi

echo ""
echo "✅ Deployment complete!"
echo ""
echo "📍 Your Space URL: $SPACE_URL"
echo ""
echo "⚠️  IMPORTANT: Don't forget to set your GOOGLE_API_KEY secret!"
echo "   1. Go to: $SPACE_URL/settings"
echo "   2. Scroll to 'Repository secrets'"
echo "   3. Add secret: GOOGLE_API_KEY = your_api_key"
echo ""
echo "🎉 Done! Your app will be live in a few minutes."
