# 🎵 IK Music Platform Setup Instructions

## 🚀 **Complete Setup Guide for Music Data Collection System**

This guide will walk you through setting up the comprehensive music data collection system that integrates Spotify, YouTube, MusicBrainz, LastFM, and connects directly to Supabase.

## 📋 **Prerequisites**

- Python 3.8+ installed
- Access to Supabase project
- API keys for various services

## 🔧 **Step 1: Install Dependencies**

```bash
# Install all required packages
pip install -r requirements.txt

# Or install individually if you prefer:
pip install pandas numpy supabase psycopg2-binary asyncpg
pip install spotipy google-api-python-client requests
pip install musicbrainzngs pylast
pip install plotly matplotlib seaborn streamlit
pip install python-dotenv loguru rich schedule
```

## 🔑 **Step 2: Set Up Environment Variables**

Create a `.env` file in your project root with the following variables:

```bash
# Spotify API Credentials
SPOTIPY_CLIENT_ID=your_spotify_client_id_here
SPOTIPY_CLIENT_SECRET=your_spotify_client_secret_here

# YouTube Data API v3
YOUTUBE_API_KEY=your_youtube_api_key_here

# News API
NEWS_API_KEY=your_news_api_key_here

# Supabase Database Connection (Direct PostgreSQL)
SUPABASE_HOST=your_project_ref.supabase.co
SUPABASE_PORT=5432
SUPABASE_DATABASE=postgres
SUPABASE_USER=postgres
SUPABASE_PASSWORD=your_database_password_here

# LastFM API
LASTFM_API_KEY=your_lastfm_api_key_here
LASTFM_API_SECRET=your_lastfm_api_secret_here

# Optional: MusicBrainz (No API key needed)
MUSICBRAINZ_USER_AGENT=IKMusic/1.0.0 (your-email@domain.com)
```

## 🗄️ **Step 3: Set Up Supabase Database**

### **3.1 Create Supabase Project**
1. Go to [supabase.com](https://supabase.com)
2. Create a new project
3. Note your project reference and database password

### **3.2 Get Database Connection Details**
1. In your Supabase dashboard, go to **Settings** → **Database**
2. Copy the connection details:
   - Host: `your_project_ref.supabase.co`
   - Database: `postgres`
   - Port: `5432`
   - User: `postgres`
   - Password: Your database password

### **3.3 Create Database Tables**
```bash
# Test the database connection and create tables
python3 supabase_direct.py
```

## 🎵 **Step 4: Test Individual Integrations**

### **4.1 Test MusicBrainz Integration**
```bash
python3 musicbrainz_integration.py
```

### **4.2 Test LastFM Integration**
```bash
python3 lastfm_integration.py
```

### **4.3 Test Comprehensive Collection**
```bash
python3 comprehensive_collector.py
```

## 🔍 **Step 5: Verify Data Collection**

### **5.1 Check Database Tables**
```bash
# Connect to your database and verify tables were created
psql -h your_project_ref.supabase.co -U postgres -d postgres

# List tables
\dt

# Check artist data
SELECT * FROM artists LIMIT 5;

# Check comprehensive view
SELECT * FROM artist_comprehensive_view LIMIT 5;
```

### **5.2 Test Data Insertion**
```bash
# Run the comprehensive collector test
python3 test_comprehensive_collection.py
```

## 📊 **Step 6: Integration with Streamlit App**

### **6.1 Update Your Streamlit App**
The comprehensive collector is already integrated with your existing Streamlit app. You can now:

- Display real-time data from all sources
- Show comprehensive artist profiles
- Track fantasy league performance
- Display MusicBrainz metadata

### **6.2 Launch Your Enhanced App**
```bash
# Use your existing launcher
./LAUNCH_APP.command

# Or run directly
streamlit run enhanced_streamlit_app.py
```

## 🚨 **Troubleshooting**

### **Common Issues and Solutions**

#### **1. Database Connection Failed**
```
❌ Failed to connect to database: connection to server failed
```
**Solution**: Check your Supabase credentials and ensure the database is accessible.

#### **2. API Rate Limits**
```
❌ Error: Rate limit exceeded
```
**Solution**: The system includes built-in rate limiting. Increase delays if needed.

#### **3. Missing Dependencies**
```
❌ ModuleNotFoundError: No module named 'psycopg2'
```
**Solution**: Install missing packages with `pip install -r requirements.txt`

#### **4. MusicBrainz API Errors**
```
❌ 400 Client Error: Bad Request
```
**Solution**: The system handles this automatically with fallback data.

## 📈 **Performance Optimization**

### **Database Indexes**
The system automatically creates indexes for optimal performance:
- Artist name lookups
- Platform-specific statistics
- Time-based queries

### **Rate Limiting**
Built-in rate limiting ensures API compliance:
- Spotify: 1 request/second
- YouTube: 1 request/second  
- MusicBrainz: 1 request/second
- LastFM: 5 requests/second

### **Batch Processing**
Process multiple artists efficiently:
```python
from comprehensive_collector import ComprehensiveMusicCollector

collector = ComprehensiveMusicCollector()
results = collector.collect_from_artist_list(artist_list)
```

## 🔄 **Automated Data Collection**

### **Scheduled Updates**
```python
import schedule
import time

def update_all_artists():
    collector = ComprehensiveMusicCollector()
    collector.collect_from_artist_list(your_artist_list)

# Schedule daily updates at 2 AM
schedule.every().day.at("02:00").do(update_all_artists)

while True:
    schedule.run_pending()
    time.sleep(60)
```

### **Real-time Monitoring**
```python
# Get collection statistics
stats = collector.get_collection_stats()
print(f"Artists processed: {stats['artists_processed']}")
print(f"Data sources: {stats['spotify_data_collected']} Spotify, {stats['musicbrainz_data_collected']} MusicBrainz")
```

## 🎯 **Next Steps**

1. **Test the system** with a few artists
2. **Verify data quality** in your database
3. **Integrate with your Streamlit app**
4. **Set up automated collection** schedules
5. **Monitor performance** and optimize as needed

## 📞 **Support**

If you encounter issues:
1. Check the logs in `data_collection.log`
2. Verify all environment variables are set
3. Test individual integrations separately
4. Check API rate limits and quotas

## 🎉 **Success Indicators**

You'll know everything is working when:
- ✅ Database tables are created successfully
- ✅ MusicBrainz integration returns artist data
- ✅ Spotify and YouTube data is collected
- ✅ Data is saved to your Supabase database
- ✅ Your Streamlit app displays comprehensive artist information

---

**🎵 Your IK Music Platform is now ready to collect comprehensive data from multiple sources and provide the ultimate music analytics experience!**
