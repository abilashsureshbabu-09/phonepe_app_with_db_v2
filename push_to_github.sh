#!/bin/bash

# PhonePe App - GitHub Push Script
# This script stages, commits, and pushes all changes to GitHub

set -e  # Exit on error

cd "/Users/abilashsureshbabu/Downloads/Phone Pay/phonepe_app_with_db_v2"

echo "📁 Current directory: $(pwd)"
echo ""

# Show git status
echo "📊 Git Status:"
git status
echo ""

# Stage all changes
echo "📝 Staging all files..."
git add .
echo "✅ Files staged"
echo ""

# Commit changes
echo "💾 Committing changes..."
git commit -m "Update: Deployment configuration, Streamlit Cloud setup, and documentation

- Added DEPLOYMENT.md with comprehensive deployment guide
- Added STREAMLIT_DEPLOYMENT_STEPS.md with step-by-step instructions
- Updated requirements.txt with latest compatible versions
- Created .streamlit/secrets.toml template for Streamlit Cloud
- Added .gitignore to exclude sensitive files and cache
- Improved project structure for cloud deployment"

echo "✅ Commit successful"
echo ""

# Push to GitHub
echo "🚀 Pushing to GitHub (main branch)..."
git push -u origin main

echo ""
echo "✅ All changes pushed to GitHub successfully!"
echo ""
echo "🎉 Your app is now ready for Streamlit Cloud deployment"
echo "📍 Visit: https://share.streamlit.io"
echo "📚 Follow steps in STREAMLIT_DEPLOYMENT_STEPS.md"
