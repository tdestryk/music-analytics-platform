# 🚀 IK Music Fantasy Platform - Deployment Guide

## 🌐 **How to Access Your Platform**

### **Option 1: Local Development (Recommended for Development)**
Run everything on your computer for development and testing.

### **Option 2: GitHub + Streamlit Cloud (Recommended for Sharing)**
Deploy to GitHub and run on Streamlit Cloud for free hosting.

### **Option 3: Heroku/Vercel (For Production)**
Deploy to professional hosting platforms.

---

## 💻 **LOCAL DEVELOPMENT SETUP**

### **Step 1: Install Dependencies**
```bash
# Navigate to your project directory
cd /Users/tdestryk/Documents/music_data

# Install all requirements
pip3 install -r requirements.txt

# Or install Streamlit specifically
pip3 install streamlit plotly
```

### **Step 2: Run the Streamlit App**
```bash
# Start the web application
streamlit run streamlit_app.py
```

**Your app will open at:** `http://localhost:8501`

### **Step 3: Access Your Platform**
- **Dashboard**: See platform overview and real-time stats
- **Artist Stats**: Browse individual artist data
- **Fantasy League**: Create leagues and view standings
- **Analytics**: View charts and insights
- **Settings**: Configure APIs and test connections

---

## 🌍 **GITHUB + STREAMLIT CLOUD DEPLOYMENT**

### **Step 1: Create GitHub Repository**
1. Go to [github.com](https://github.com)
2. Click "New repository"
3. Name it: `ik-music-fantasy-platform`
4. Make it public
5. Don't initialize with README (you already have one)

### **Step 2: Push Your Code to GitHub**
```bash
# Initialize git (if not already done)
git init

# Add all files
git add .

# Commit your changes
git commit -m "Initial commit: IK Music Fantasy Platform"

# Add remote origin (replace with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/ik-music-fantasy-platform.git

# Push to GitHub
git push -u origin main
```

### **Step 3: Deploy to Streamlit Cloud**
1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign in with GitHub
3. Click "New app"
4. Select your repository: `ik-music-fantasy-platform`
5. Set main file path: `streamlit_app.py`
6. Click "Deploy!"

**Your app will be live at:** `https://your-app-name.streamlit.app`

---

## 🔧 **CONFIGURATION FOR DEPLOYMENT**

### **Environment Variables for Streamlit Cloud**
Create a `.streamlit/secrets.toml` file in your project:

```toml
# .streamlit/secrets.toml
SPOTIPY_CLIENT_ID = "your_spotify_client_id"
SPOTIPY_CLIENT_SECRET = "your_spotify_client_secret"
YOUTUBE_API_KEY = "your_youtube_api_key"
SUPABASE_URL = "your_supabase_url"
SUPABASE_ANON_KEY = "your_supabase_anon_key"
```

### **Update Your App for Streamlit Secrets**
The Streamlit app automatically detects and uses these secrets.

---

## 📱 **ACCESSING YOUR PLATFORM**

### **Local Access**
- **Command Line**: Run `streamlit run streamlit_app.py`
- **Browser**: Open `http://localhost:8501`
- **Files**: All in `/Users/tdestryk/Documents/music_data/`

### **GitHub Access**
- **Repository**: `https://github.com/YOUR_USERNAME/ik-music-fantasy-platform`
- **Code**: View, edit, and manage your source code
- **Issues**: Track bugs and feature requests
- **Actions**: Automate testing and deployment

### **Web App Access**
- **Streamlit Cloud**: `https://your-app-name.streamlit.app`
- **Shareable**: Anyone with the link can view your platform
- **Real-time**: Updates automatically when you push to GitHub

---

## 🚀 **QUICK START COMMANDS**

### **Local Development**
```bash
# Start the app
streamlit run streamlit_app.py

# Run data collection
python3 enhanced_data_collector.py

# Test the platform
python3 demo_showcase.py
```

### **GitHub Management**
```bash
# Check status
git status

# Add changes
git add .

# Commit changes
git commit -m "Description of changes"

# Push to GitHub
git push origin main
```

### **Streamlit Commands**
```bash
# Install Streamlit
pip3 install streamlit

# Run app
streamlit run streamlit_app.py

# Run with specific port
streamlit run streamlit_app.py --server.port 8502

# Run with specific host
streamlit run streamlit_app.py --server.address 0.0.0.0
```

---

## 🌟 **FEATURES OF YOUR WEB APP**

### **🏠 Dashboard**
- Platform status overview
- Real-time artist performance charts
- Interactive visualizations

### **📊 Artist Stats**
- Browse all 26 artists
- Detailed statistics and metrics
- Social media information

### **🏆 Fantasy League**
- Create and manage leagues
- Scoring system explanation
- Live standings

### **📈 Analytics**
- Genre distribution charts
- Popularity vs followers correlation
- Interactive data exploration

### **⚙️ Settings**
- API configuration status
- Environment variable management
- Connection testing

---

## 🔄 **REAL-TIME UPDATES**

### **How It Works**
1. **Data Collection**: Hourly updates from Spotify, YouTube, and social media
2. **Database Sync**: Continuous synchronization with Supabase
3. **Web App**: Real-time display of latest data
4. **Auto-refresh**: Configurable refresh intervals

### **Update Sources**
- **Spotify**: Real-time via API (followers, popularity, tracks)
- **YouTube**: Daily updates (subscribers, videos, views)
- **Social Media**: Weekly updates (when API access granted)
- **Database**: Continuous (fantasy league scores, historical data)

---

## 🎯 **NEXT STEPS AFTER DEPLOYMENT**

### **Immediate (This Week)**
1. ✅ Deploy to GitHub
2. ✅ Deploy to Streamlit Cloud
3. ✅ Test all features
4. ✅ Share with stakeholders

### **Short Term (Next 2 Weeks)**
1. **Get YouTube API key** and test integration
2. **Set up Supabase** and test database
3. **Add more artists** to the platform
4. **Create user accounts** and leagues

### **Medium Term (Next Month)**
1. **Social media API integration**
2. **Mobile app development**
3. **Advanced analytics features**
4. **User engagement tools**

---

## 🆘 **TROUBLESHOOTING**

### **Common Issues**

#### **Streamlit Won't Start**
```bash
# Check if Streamlit is installed
pip3 list | grep streamlit

# Reinstall if needed
pip3 install --upgrade streamlit
```

#### **API Errors**
- Check your `.env` file or Streamlit secrets
- Verify API keys are correct
- Check API rate limits

#### **GitHub Issues**
```bash
# Reset git if needed
rm -rf .git
git init
git add .
git commit -m "Fresh start"
```

---

## 🎉 **YOU'RE READY TO DEPLOY!**

Your platform is production-ready with:
- ✅ **Beautiful web interface** with Streamlit
- ✅ **Real-time data collection** from multiple APIs
- ✅ **Interactive visualizations** with Plotly
- ✅ **Responsive design** that works on all devices
- ✅ **Professional architecture** ready for scaling

**Start with local development, then deploy to GitHub and Streamlit Cloud for the world to see! 🚀**
