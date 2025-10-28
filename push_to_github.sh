#!/bin/bash

# GitHub Push Script
# Pushes the cleaned-up project to GitHub

echo "🚀 GitHub Push Script"
echo "====================="
echo ""

# Get GitHub details
read -p "Enter your GitHub username: " GITHUB_USERNAME
read -p "Enter repository name (e.g., text-to-sql-system): " REPO_NAME

echo ""
echo "📋 Repository will be: https://github.com/$GITHUB_USERNAME/$REPO_NAME"
echo ""
read -p "Is this correct? (y/n): " CONFIRM

if [ "$CONFIRM" != "y" ] && [ "$CONFIRM" != "Y" ]; then
    echo "❌ Cancelled"
    exit 0
fi

# Add GitHub remote
echo ""
echo "🔗 Adding GitHub remote..."
GITHUB_URL="https://github.com/$GITHUB_USERNAME/$REPO_NAME.git"

# Remove existing origin if it exists
git remote remove origin 2>/dev/null

# Add GitHub remote
git remote add origin $GITHUB_URL
echo "✅ GitHub remote added: $GITHUB_URL"

# Show current status
echo ""
echo "📋 Current status:"
git status --short

# Commit any remaining changes
echo ""
echo "💾 Committing cleaned-up project..."
git add .
git commit -m "Clean up and prepare for GitHub" || echo "Nothing to commit"

# Push to GitHub
echo ""
echo "🚀 Pushing to GitHub..."
echo "⚠️  You will be prompted for credentials:"
echo "    Username: $GITHUB_USERNAME"
echo "    Password: Your GitHub Personal Access Token (not your password!)"
echo ""
echo "📝 Get token from: https://github.com/settings/tokens"
echo "    Required permissions: repo (Full control of private repositories)"
echo ""

git push -u origin main

# Check if push was successful
if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Successfully pushed to GitHub!"
    echo ""
    echo "🌐 Your repository: https://github.com/$GITHUB_USERNAME/$REPO_NAME"
    echo ""
    echo "📝 Next steps:"
    echo "   1. Visit your repository"
    echo "   2. Add a nice description"
    echo "   3. Add topics/tags"
    echo "   4. Share it!"
else
    echo ""
    echo "❌ Push failed!"
    echo ""
    echo "🔧 Troubleshooting:"
    echo "   1. Make sure the repository exists on GitHub"
    echo "      Create it at: https://github.com/new"
    echo "   2. Use Personal Access Token, not password"
    echo "      Get token: https://github.com/settings/tokens"
    echo "   3. Ensure token has 'repo' permissions"
    echo ""
    echo "🔄 Alternative: Manual push with token:"
    echo "   git push https://$GITHUB_USERNAME:YOUR_TOKEN@github.com/$GITHUB_USERNAME/$REPO_NAME.git main"
    exit 1
fi

echo ""
echo "🎉 All done! Your project is now on GitHub!"
