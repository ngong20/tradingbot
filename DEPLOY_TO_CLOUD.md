# 🚀 Deploy CryptoAI Trading Bot to Streamlit Cloud

## 📋 Step-by-Step Guide

### Step 1: Initialize Git Repository

```bash
# Initialize git in your project folder
git init

# Add all files
git add .

# Make first commit
git commit -m "Initial commit: CryptoAI Trading Bot"
```

### Step 2: Create GitHub Repository

1. Go to **https://github.com/new**
2. Name your repository: `cryptoai-trading-bot`
3. Make it **Public** (required for free Streamlit Cloud)
4. Don't initialize with README (we already have files)
5. Click **Create repository**

### Step 3: Push to GitHub

```bash
# Add GitHub as remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/cryptoai-trading-bot.git

# Push to GitHub
git branch -M main
git push -u origin main
```

### Step 4: Deploy to Streamlit Cloud

1. Go to **https://share.streamlit.io/**
2. Click **"New app"**
3. Connect your GitHub account (if not already)
4. Select:
   - Repository: `YOUR_USERNAME/cryptoai-trading-bot`
   - Branch: `main`
   - Main file path: `simple_dashboard.py`
5. Click **"Deploy"**

### Step 5: Configure Secrets (Optional)

If you need API keys:

1. In Streamlit Cloud dashboard, click your app
2. Go to **Settings** → **Secrets**
3. Add your secrets in TOML format:

```toml
[api]
binance_key = "your_api_key"
binance_secret = "your_secret"

[database]
db_url = "your_database_url"
```

---

## 🎯 Quick Commands (Copy & Paste)

### First Time Setup:

```bash
# 1. Initialize git
git init

# 2. Add files
git add .

# 3. Commit
git commit -m "Initial commit: CryptoAI Trading Bot"

# 4. Add remote (REPLACE YOUR_USERNAME!)
git remote add origin https://github.com/YOUR_USERNAME/cryptoai-trading-bot.git

# 5. Push
git branch -M main
git push -u origin main
```

### For Updates (After initial setup):

```bash
# Add changes
git add .

# Commit changes
git commit -m "Update: describe your changes"

# Push to GitHub (auto-deploys to Streamlit Cloud)
git push
```

---

## 📝 Important Notes

### ✅ What's Included for Deployment:

- ✓ `simple_dashboard.py` - Main Streamlit app
- ✓ `simple_bot.py` - API server
- ✓ `requirements_streamlit.txt` - Dependencies
- ✓ `.streamlit/config.toml` - Configuration
- ✓ `.gitignore` - Ignore sensitive files

### ⚠️ Important Limitations:

1. **API Server Won't Run on Streamlit Cloud**
   - Streamlit Cloud only runs the dashboard
   - The `simple_bot.py` (FastAPI) needs separate hosting
   
2. **Solutions:**
   - **Option A**: Use the dashboard standalone (mock data)
   - **Option B**: Host API on Heroku/Railway/Render (free tiers available)
   - **Option C**: Run API locally, dashboard on cloud

### 🔧 For Local + Cloud Setup:

**Dashboard on Cloud:**
- Deployed to Streamlit Cloud
- URL: `https://your-app.streamlit.app`

**API Running Locally:**
- Update `simple_dashboard.py` line 17:
  ```python
  API_BASE = "http://your-local-ip:8000"
  ```

---

## 🌐 Alternative: Full Cloud Deployment

### For complete cloud deployment (API + Dashboard):

**Option 1: Railway.app (Recommended)**
```bash
# Install Railway CLI
npm i -g @railway/cli

# Login
railway login

# Initialize
railway init

# Deploy
railway up
```

**Option 2: Render.com**
1. Go to https://render.com
2. Connect GitHub
3. Create Web Service
4. Select your repo
5. Build command: `pip install -r requirements.txt`
6. Start command: `uvicorn simple_bot:app --host 0.0.0.0 --port $PORT`

**Option 3: Heroku**
```bash
# Install Heroku CLI
heroku login
heroku create cryptoai-trading-bot
git push heroku main
```

---

## ✨ Recommended Approach for Beginners

### **Streamlit Cloud (Dashboard Only - Easiest)**

1. Follow Steps 1-4 above
2. Use mock data in dashboard
3. No API needed for demo

Your app will be live at:
`https://cryptoai-trading-bot-yourname.streamlit.app`

---

## 🆘 Troubleshooting

### Error: "ModuleNotFoundError"
- Make sure `requirements_streamlit.txt` is in root folder
- Check all imports are listed in requirements

### Error: "Port already in use"
- This won't happen on Streamlit Cloud
- Cloud automatically assigns ports

### Dashboard won't load
- Check Streamlit Cloud logs
- Verify `simple_dashboard.py` is the main file path
- Make sure dependencies are correct

---

## 📚 Resources

- **Streamlit Cloud Docs**: https://docs.streamlit.io/streamlit-community-cloud
- **GitHub Docs**: https://docs.github.com/en/get-started
- **Railway Docs**: https://docs.railway.app
- **Render Docs**: https://render.com/docs

---

## 🎉 You're Ready to Deploy!

Follow the steps above and your trading bot will be live in the cloud! 🚀

For the easiest deployment:
1. Create GitHub repo
2. Push code
3. Deploy on Streamlit Cloud
4. Share your live app! 🌐

