#!/bin/bash
# Complete GitHub Push Script for PhonePe App

set -e  # Exit on any error

# Navigate to project directory
cd "/Users/abilashsureshbabu/Downloads/Phone Pay/phonepe_app_with_db_v2"

echo "=================================="
echo "PhonePe App - GitHub Push Script"
echo "=================================="
echo ""

# Step 1: Show current status
echo "📊 Current Git Status:"
echo "---"
git status --short
echo ""

# Step 2: Stage all changes
echo "📝 Staging all files..."
git add .
echo "✅ Files staged successfully"
echo ""

# Step 3: Commit with comprehensive message
echo "💾 Creating commit..."
git commit -m "Update: Deployment configuration, Streamlit Cloud setup, and documentation

- Added DEPLOYMENT.md with comprehensive deployment guide
- Added STREAMLIT_DEPLOYMENT_STEPS.md with step-by-step instructions
- Updated requirements.txt with latest compatible versions (Streamlit 1.28.0+)
- Created .streamlit/secrets.toml template for Streamlit Cloud secrets
- Added .gitignore to exclude sensitive files and cache
- Improved project structure for cloud deployment
- Added push_to_github.sh automation script"

echo "✅ Commit created successfully"
echo ""

# Step 4: Push to GitHub
echo "🚀 Pushing to GitHub (main branch)..."
git push -u origin main

echo ""
echo "=================================="
echo "✅ SUCCESS!"
echo "=================================="
echo ""
echo "Your changes have been pushed to GitHub!"
echo ""
echo "Next Steps:"
echo "1. Visit: https://share.streamlit.io"
echo "2. Sign in with your GitHub account"
echo "3. Click 'Create app'"
echo "4. Select repository: abilashsureshbabu-09/phonepe_app_with_db_v2"
echo "5. Set main file to: streamlit_app/app.py"
echo "6. Configure secrets for database connection"
echo "7. Deploy!"
echo ""
echo "For detailed instructions, see: STREAMLIT_DEPLOYMENT_STEPS.md"
echo ""
