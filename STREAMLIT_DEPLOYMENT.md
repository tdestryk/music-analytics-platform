# 🚀 Streamlit Cloud Deployment Guide

## 📋 **Prerequisites**

Before deploying to Streamlit Cloud, ensure you have:

1. ✅ **GitHub Account**: Your code must be in a GitHub repository
2. ✅ **Streamlit Account**: Sign up at [share.streamlit.io](https://share.streamlit.io)
3. ✅ **API Keys**: Configure all required services

## 🔑 **Required API Keys**

### **1. Spotify API**
- ✅ Already configured in your .env file
- Client ID: `4946206e59664732ae535bac00078c4c`
- Client Secret: `a9613f1daec646a0984ae7c1e762890e`

### **2. YouTube Data API v3**
- 🔄 **Need to configure**
- Get from [Google Cloud Console](https://console.cloud.google.com/)
- Enable "YouTube Data API v3" and create API key

### **3. Supabase Database**
- 🔄 **Need to configure**
- Project URL and database credentials
- Run database setup scripts

### **4. LastFM API**
- 🔄 **Need to configure**
- Get from [Last.fm API](https://www.last.fm/api)
- Create application and get API key

## 🗄️ **Database Setup**

### **1. Create Supabase Project**
1. Go to [supabase.com](https://supabase.com)
2. Create new project
3. Note your project URL and database password

### **2. Run Database Scripts**
```sql
-- Run this in your Supabase SQL editor
-- File: database_schema.sql
```

### **3. Update Environment Variables**
```bash
SUPABASE_URL=https://yourproject.supabase.co
SUPABASE_PASSWORD=your_database_password
```

## 🚀 **Deploy to Streamlit Cloud**

### **Step 1: Push to GitHub**
```bash
git add .
git commit -m "Ready for Streamlit Cloud deployment"
git push origin main
```

### **Step 2: Deploy on Streamlit Cloud**
1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign in with GitHub
3. Click "New app"
4. Select your repository: `music-fantasy-platform`
5. Set main file path: `enhanced_streamlit_app.py`
6. Click "Deploy!"

### **Step 3: Configure Environment Variables**
In Streamlit Cloud dashboard:
1. Go to your app settings
2. Add these secrets:

```toml
SPOTIPY_CLIENT_ID = "4946206e59664732ae535bac00078c4c"
SPOTIPY_CLIENT_SECRET = "a9613f1daec646a0984ae7c1e762890e"
YOUTUBE_API_KEY = "your_youtube_api_key"
SUPABASE_URL = "https://yourproject.supabase.co"
SUPABASE_PASSWORD = "your_database_password"
LASTFM_API_KEY = "your_lastfm_api_key"
```

## 🔧 **Local Testing Before Deployment**

### **Test with Virtual Environment**
```bash
# Activate virtual environment
source venv/bin/activate

# Test the app locally
streamlit run enhanced_streamlit_app.py

# Test data collection
python3 test_integration.py
```

### **Verify All Integrations**
```bash
# Test individual services
python3 test_spotify.py
python3 test_system.py
```

## 📊 **Deployment Checklist**

- [ ] All API keys configured
- [ ] Database tables created
- [ ] Local testing successful
- [ ] Code pushed to GitHub
- [ ] Streamlit Cloud app created
- [ ] Environment variables set in Streamlit Cloud
- [ ] App deployed and accessible

## 🌐 **Post-Deployment**

### **Access Your App**
- URL: `https://your-app-name.streamlit.app`
- Share with investors, team members, or users

### **Monitor Performance**
- Check Streamlit Cloud dashboard for:
  - App performance
  - Error logs
  - Usage statistics

### **Update and Iterate**
- Push code changes to GitHub
- Streamlit Cloud automatically redeploys
- Monitor for any deployment issues

## 🚨 **Troubleshooting**

### **Common Issues**
1. **Import Errors**: Check requirements.txt
2. **API Errors**: Verify environment variables
3. **Database Errors**: Check Supabase connection
4. **Deployment Failures**: Check Streamlit Cloud logs

### **Get Help**
- Streamlit Cloud documentation
- GitHub issues
- Community forums

---

**🎵 Your Music Fantasy Platform will be live on Streamlit Cloud! 🚀**
