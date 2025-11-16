# 🚀 Deployment Guide - PhonePe Analytics App

This guide covers deploying your PhonePe Analytics app to both **GitHub** and **Streamlit Cloud**.

---

## 📋 Table of Contents

1. [GitHub Setup](#github-setup)
2. [Streamlit Cloud Deployment](#streamlit-cloud-deployment)
3. [Environment Variables](#environment-variables)
4. [Troubleshooting](#troubleshooting)

---

## GitHub Setup

### Step 1: Verify Git is Initialized
```bash
cd /Users/abilashsureshbabu/Downloads/Phone\ Pay/phonepe_app_with_db_v2
git status
```

### Step 2: Add Remote Repository (if not already added)
```bash
git remote add origin https://github.com/abilashsureshbabu-09/phonepe_app_with_db_v2.git
# Or update if already exists:
git remote set-url origin https://github.com/abilashsureshbabu-09/phonepe_app_with_db_v2.git
```

### Step 3: Verify Remote
```bash
git remote -v
```

### Step 4: Configure Git (if needed)
```bash
git config user.name "Your Name"
git config user.email "your.email@example.com"
```

### Step 5: Add and Commit Changes
```bash
git add .
git commit -m "Update: Enhanced deployment documentation and Streamlit configuration"
```

### Step 6: Push to GitHub
```bash
git push -u origin main
```

**Note:** If you encounter authentication issues:
- Use SSH: `git remote set-url origin git@github.com:abilashsureshbabu-09/phonepe_app_with_db_v2.git`
- Or create a Personal Access Token (PAT) at github.com/settings/tokens and use it as password

---

## Streamlit Cloud Deployment

### Prerequisites
1. **GitHub Account** - Repository must be public or account must have access
2. **Streamlit Account** - Sign up at https://share.streamlit.io
3. **Python 3.8+** - Ensure compatibility

### Step 1: Go to Streamlit Cloud
1. Visit https://share.streamlit.io
2. Click **"Create app"**
3. Sign in with GitHub if prompted

### Step 2: Connect Repository
1. Select your GitHub repository: `abilashsureshbabu-09/phonepe_app_with_db_v2`
2. Choose the branch: `main`
3. Set main file path: `streamlit_app/app.py`

### Step 3: Configure Secrets
1. Click **"Advanced settings"** (gear icon)
2. In the **"Secrets"** section, add your database configuration:

```toml
# For SQLite (local testing):
DB_DRIVER = "sqlite"
DB_NAME = "sample.db"

# OR for PostgreSQL (production):
DB_DRIVER = "postgresql"
DB_HOST = "your-db-host.com"
DB_PORT = "5432"
DB_NAME = "phonepe_db"
DB_USER = "your-username"
DB_PASSWORD = "your-password"
```

### Step 4: Deploy
1. Click **"Deploy"**
2. Wait for the build to complete (2-5 minutes)
3. Your app will be live at: `https://phonepe-analytics-your-app-name.streamlit.app`

---

## Environment Variables

### Local Development
Create a `.env` file in the project root:
```
DB_DRIVER=sqlite
DB_NAME=data/sample.db
```

### Streamlit Cloud Secrets
Add these in the Streamlit dashboard under **Secrets**:

**For SQLite:**
```toml
DB_DRIVER = "sqlite"
DB_NAME = "sample.db"
```

**For PostgreSQL:**
```toml
DB_DRIVER = "postgresql"
DB_HOST = "your-postgres-host"
DB_PORT = "5432"
DB_NAME = "phonepe_db"
DB_USER = "your-username"
DB_PASSWORD = "your-secure-password"
```

---

## Important Notes

### Database Selection
- **Local/Dev:** Use SQLite (sample.db)
- **Production:** Use PostgreSQL for better performance and scalability

### File Structure for Deployment
```
phonepe_app_with_db_v2/
├── streamlit_app/
│   ├── app.py                 (MAIN FILE)
│   ├── business_analytics.py
│   ├── pages/
│   │   └── business_analytics.py
│   └── india_states.geojson
├── etl/
│   ├── db.py
│   ├── etl.py
│   └── loaders.py
├── sql/
│   └── schema.sql
├── requirements.txt           (CRITICAL)
├── init_local.py
└── DEPLOYMENT.md
```

### requirements.txt - Must Include
```
streamlit>=1.20
pandas>=1.5
sqlalchemy>=1.4
psycopg2-binary>=2.9
plotly>=5.0
folium>=0.12
streamlit-folium>=0.6
```

### .gitignore - Exclude These Files
```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
.venv/
env/

# Environment
.env
.env.local

# Database
*.db
data/sample.db

# IDE
.vscode/
.idea/
*.swp

# OS
.DS_Store
Thumbs.db

# Cache
.streamlit/
```

---

## Troubleshooting

### Issue: "ModuleNotFoundError" on Streamlit Cloud
**Solution:** 
1. Ensure all packages are in `requirements.txt`
2. Run locally: `pip install -r requirements.txt`
3. Check `streamlit_app/app.py` uses correct import paths

### Issue: Database Connection Failed
**Solution:**
1. Verify credentials in **Secrets** on Streamlit dashboard
2. Ensure database is accessible from Streamlit Cloud IP
3. For PostgreSQL, check firewall rules allow connections

### Issue: GeoJSON Map Not Showing
**Solution:**
1. Verify `india_states.geojson` exists in `streamlit_app/`
2. Check file path in code: `streamlit_app/india_states.geojson`
3. Ensure valid GeoJSON format

### Issue: App Loading Slowly
**Solution:**
1. Enable caching in code (already done with `@st.cache_data`)
2. Optimize database queries
3. Consider using CDN for static assets

### Issue: Changes Not Reflecting After Push
**Solution:**
1. Streamlit Cloud auto-redeploys on push
2. Wait 30-60 seconds for redeployment
3. Hard refresh browser (Cmd+Shift+R on Mac)
4. Check deployment logs in Streamlit dashboard

---

## Deployment Checklist

- [ ] Requirements.txt updated with all dependencies
- [ ] .gitignore configured to exclude sensitive files
- [ ] All files committed to GitHub
- [ ] GitHub repository is accessible
- [ ] Streamlit account created
- [ ] Secrets configured in Streamlit dashboard
- [ ] Main file path set to `streamlit_app/app.py`
- [ ] Deploy button clicked and build successful
- [ ] App is live and accessible

---

## Quick Command Reference

```bash
# Local development
python init_local.py                    # Initialize local database
streamlit run streamlit_app/app.py      # Run app locally

# Git operations
git status                              # Check status
git add .                               # Stage changes
git commit -m "Your message"            # Commit
git push origin main                    # Push to GitHub
git log --oneline                       # View commit history

# View logs on Streamlit Cloud
# Go to: https://share.streamlit.io > Your App > Manage > Logs
```

---

## Support

For issues, refer to:
- Streamlit Docs: https://docs.streamlit.io
- Streamlit Community: https://discuss.streamlit.io
- Your GitHub repository issues

---

**Last Updated:** November 2025
