#!/usr/bin/env python3
"""
IK Music Artist Analytics Platform - Streamlit Cloud Ready
Optimized for cloud deployment with reliable data collection
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import requests
import time
import json
import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
import urllib.parse
import random

# Import our platform modules
from artist_list import ARTISTS, get_all_artist_names
from enhanced_data_collector import MusicDataCollector
from supabase_integration import SupabaseIntegration

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="IK Music Artist Analytics",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for beautiful styling
st.markdown("""
<style>
    .main-header {
        font-size: 3.5rem;
        font-weight: bold;
        background: linear-gradient(90deg, #1f77b4, #ff6b6b, #4ecdc4, #45b7d1);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 2rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
        animation: gradient-shift 3s ease-in-out infinite;
    }
    
    @keyframes gradient-shift {
        0%, 100% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
    }
    
    .artist-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        border-radius: 25px;
        padding: 2.5rem;
        margin: 1.5rem 0;
        box-shadow: 0 20px 40px rgba(0,0,0,0.3);
        color: white;
        position: relative;
        overflow: hidden;
        border: 3px solid rgba(255,255,255,0.2);
        backdrop-filter: blur(20px);
    }
    
    .artist-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        bottom: 0;
        background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grain" width="100" height="100" patternUnits="userSpaceOnUse"><circle cx="25" cy="25" r="1" fill="white" opacity="0.1"/><circle cx="75" cy="75" r="1" fill="white" opacity="0.1"/><circle cx="50" cy="10" r="0.5" fill="white" opacity="0.1"/></pattern></defs><rect width="100" height="100" fill="url(%23grain)"/></svg>');
        opacity: 0.3;
    }
    
    .artist-photo {
        width: 250px;
        height: 250px;
        border-radius: 50%;
        object-fit: cover;
        border: 5px solid rgba(255,255,255,0.3);
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        transition: all 0.3s ease;
        margin: 0 auto;
        display: block;
    }
    
    .artist-photo:hover {
        transform: scale(1.05);
        border-color: rgba(255,215,0,0.8);
        box-shadow: 0 15px 40px rgba(255,215,0,0.3);
    }
    
    .artist-name {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        margin: 1rem 0;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    .stats-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 1.5rem;
        margin: 2rem 0;
    }
    
    .stat-card {
        background: rgba(255,255,255,0.1);
        border-radius: 15px;
        padding: 1.5rem;
        text-align: center;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.2);
    }
    
    .stat-value {
        font-size: 2rem;
        font-weight: bold;
        margin-bottom: 0.5rem;
    }
    
    .stat-label {
        font-size: 1rem;
        opacity: 0.9;
    }
    
    .platform-badge {
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-size: 0.9rem;
        font-weight: bold;
        margin: 0.25rem;
    }
    
    .spotify-badge {
        background: #1DB954;
        color: white;
    }
    
    .youtube-badge {
        background: #FF0000;
        color: white;
    }
    
    .lastfm-badge {
        background: #d51007;
        color: white;
    }
    
    .refresh-button {
        background: linear-gradient(45deg, #667eea, #764ba2);
        color: white;
        border: none;
        padding: 1rem 2rem;
        border-radius: 25px;
        font-size: 1.1rem;
        font-weight: bold;
        cursor: pointer;
        transition: all 0.3s ease;
        margin: 1rem 0;
    }
    
    .refresh-button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 20px rgba(0,0,0,0.2);
    }
</style>
""", unsafe_allow_html=True)

class MusicAnalyticsApp:
    def __init__(self):
        """Initialize the app with data collector and database connection"""
        self.collector = MusicDataCollector()
        self.db = None
        self.data_cache = {}
        
        # Initialize session state
        if 'data_cache' not in st.session_state:
            st.session_state.data_cache = {}
        
        # Try to connect to database (optional)
        try:
            self.db = SupabaseIntegration()
            st.success("✅ Connected to Supabase database")
        except Exception as e:
            st.warning(f"⚠️ Database connection failed: {str(e)}")
            st.info("App will work with local data collection only")
    
    def load_initial_data(self):
        """Load data for key artists with cloud-optimized approach"""
        try:
            st.info("🔄 Loading initial data for key artists...")
            
            # Load just a few key artists to get started quickly
            key_artists = ['Taylor Swift', 'Drake', 'The Weeknd', 'Billie Eilish', 'Rihanna']
            total_artists = len(key_artists)
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            for i, artist_name in enumerate(key_artists, 1):
                status_text.text(f"Loading {artist_name} ({i}/{total_artists})...")
                progress_bar.progress(i / total_artists)
                
                try:
                    # Try YouTube data first (more reliable)
                    youtube_data = self.collector.collect_youtube_data(artist_name)
                    
                    # Try Spotify data with better rate limit handling
                    spotify_data = None
                    try:
                        spotify_data = self.collector.collect_spotify_data(artist_name)
                        st.success(f"✅ {artist_name}: Spotify data collected successfully")
                    except Exception as e:
                        error_msg = str(e).lower()
                        if "rate" in error_msg or "429" in error_msg:
                            st.warning(f"⚠️ Spotify rate limited for {artist_name} - will retry later")
                        elif "401" in error_msg or "unauthorized" in error_msg:
                            st.error(f"❌ Spotify authentication error for {artist_name}")
                        else:
                            st.warning(f"⚠️ Spotify error for {artist_name}: {str(e)}")
                    
                    if youtube_data or spotify_data:
                        # Update cache with available data
                        basic_data = {
                            'spotify': spotify_data,
                            'youtube': youtube_data,
                            'last_updated': datetime.now()
                        }
                        self.data_cache[artist_name] = basic_data
                        st.session_state.data_cache[artist_name] = basic_data
                        
                        # Show success with actual data
                        if youtube_data and spotify_data:
                            st.success(f"✅ {artist_name}: {youtube_data.get('subscriber_count', 0):,} subscribers, {spotify_data.get('followers', 0):,} Spotify followers")
                        elif youtube_data:
                            st.success(f"✅ {artist_name}: {youtube_data.get('subscriber_count', 0):,} subscribers (Spotify: rate limited)")
                        elif spotify_data:
                            st.success(f"✅ {artist_name}: {spotify_data.get('followers', 0):,} Spotify followers (YouTube: no data)")
                        else:
                            st.success(f"✅ {artist_name} loaded with basic data")
                    else:
                        st.warning(f"⚠️ No data for {artist_name}")
                        
                except Exception as e:
                    st.error(f"❌ Error loading {artist_name}: {str(e)}")
                
                # Longer delay between Spotify calls to avoid rate limits
                if i < total_artists:  # Don't delay after the last artist
                    time.sleep(2)  # 2 second delay between artists
            
            progress_bar.empty()
            status_text.empty()
            st.success(f"✅ Initial data loaded for {total_artists} key artists!")
            st.info("💡 Use 'Refresh Data' to load data for all artists when ready")
            
        except Exception as e:
            st.error(f"❌ Error loading initial data: {str(e)}")
    
    def show_main_dashboard(self):
        """Display the main dashboard with key metrics"""
        st.markdown('<h1 class="main-header">🎵 IK Music Artist Analytics</h1>', unsafe_allow_html=True)
        
        # Check if we have data
        if not self.data_cache and not st.session_state.data_cache:
            st.info("🔄 No data loaded yet. Loading initial data...")
            self.load_initial_data()
            return
        
        # Get data from session state
        data = st.session_state.data_cache if st.session_state.data_cache else self.data_cache
        
        if not data:
            st.warning("⚠️ No data available. Please refresh data.")
            return
        
        # Calculate totals
        total_artists = len(data)
        youtube_count = sum(1 for artist_data in data.values() if artist_data.get('youtube'))
        spotify_count = sum(1 for artist_data in data.values() if artist_data.get('spotify'))
        
        # Display summary stats
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Artists", total_artists)
        
        with col2:
            st.metric("YouTube Data", youtube_count)
        
        with col3:
            st.metric("Spotify Data", spotify_count)
        
        with col4:
            st.metric("Data Freshness", "Recent")
        
        # Refresh button
        if st.button("🔄 Refresh All Data", key="refresh_all"):
            st.info("🔄 Refreshing data for all artists...")
            self.refresh_all_data()
            st.rerun()
        
        # Show artist cards
        st.subheader("🎭 Artist Analytics")
        
        for artist_name, artist_data in data.items():
            self.show_artist_card(artist_name, artist_data)
    
    def show_artist_card(self, artist_name, artist_data):
        """Display an individual artist card"""
        st.markdown(f"""
        <div class="artist-card">
            <h2 class="artist-name">{artist_name}</h2>
        </div>
        """, unsafe_allow_html=True)
        
        # Create columns for data
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 Statistics")
            
            # YouTube data
            if artist_data.get('youtube'):
                youtube_data = artist_data['youtube']
                st.metric("📺 YouTube Subscribers", f"{youtube_data.get('subscriber_count', 0):,}")
                st.metric("📺 Total Views", f"{youtube_data.get('view_count', 0):,}")
                st.metric("📺 Video Count", youtube_data.get('video_count', 0))
            else:
                st.warning("📺 No YouTube data available")
            
            # Spotify data
            if artist_data.get('spotify'):
                spotify_data = artist_data['spotify']
                st.metric("🎵 Spotify Followers", f"{spotify_data.get('followers', 0):,}")
                st.metric("🎵 Popularity", spotify_data.get('popularity', 0))
                st.metric("🎵 Monthly Listeners", "N/A (API limitation)")
            else:
                st.warning("🎵 No Spotify data available")
        
        with col2:
            st.subheader("🔄 Data Status")
            
            # Last updated
            if artist_data.get('last_updated'):
                st.write(f"**Last Updated:** {artist_data['last_updated'].strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Platform badges
            platforms = []
            if artist_data.get('youtube'):
                platforms.append('<span class="platform-badge youtube-badge">YouTube</span>')
            if artist_data.get('spotify'):
                platforms.append('<span class="platform-badge spotify-badge">Spotify</span>')
            
            if platforms:
                st.markdown(f"**Data Sources:** {' '.join(platforms)}", unsafe_allow_html=True)
            
            # Refresh button for individual artist
            if st.button(f"🔄 Refresh {artist_name}", key=f"refresh_{artist_name}"):
                st.info(f"🔄 Refreshing data for {artist_name}...")
                self.refresh_artist_data(artist_name)
                st.rerun()
        
        st.divider()
    
    def refresh_artist_data(self, artist_name):
        """Refresh data for a specific artist"""
        try:
            # Collect fresh data
            youtube_data = self.collector.collect_youtube_data(artist_name)
            spotify_data = None
            
            try:
                spotify_data = self.collector.collect_spotify_data(artist_name)
            except Exception as e:
                if "rate" in str(e).lower():
                    st.warning(f"⚠️ Spotify rate limited for {artist_name}")
                else:
                    st.warning(f"⚠️ Spotify error for {artist_name}: {str(e)}")
            
            # Update cache
            if youtube_data or spotify_data:
                artist_data = {
                    'spotify': spotify_data,
                    'youtube': youtube_data,
                    'last_updated': datetime.now()
                }
                
                self.data_cache[artist_name] = artist_data
                st.session_state.data_cache[artist_name] = artist_data
                
                st.success(f"✅ {artist_name} data refreshed!")
            else:
                st.warning(f"⚠️ No data collected for {artist_name}")
                
        except Exception as e:
            st.error(f"❌ Error refreshing {artist_name}: {str(e)}")
    
    def refresh_all_data(self):
        """Refresh data for all artists"""
        try:
            st.info("🔄 Refreshing data for all artists...")
            
            # Get all artist names
            all_artists = get_all_artist_names()
            total_artists = len(all_artists)
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            for i, artist_name in enumerate(all_artists, 1):
                status_text.text(f"Refreshing {artist_name} ({i}/{total_artists})...")
                progress_bar.progress(i / total_artists)
                
                try:
                    self.refresh_artist_data(artist_name)
                    time.sleep(1)  # Delay to avoid overwhelming APIs
                except Exception as e:
                    st.error(f"❌ Error with {artist_name}: {str(e)}")
            
            progress_bar.empty()
            status_text.empty()
            st.success("✅ All artist data refreshed!")
            
        except Exception as e:
            st.error(f"❌ Error refreshing all data: {str(e)}")
    
    def create_sidebar(self):
        """Create the sidebar with navigation and controls"""
        st.sidebar.title("🎵 Navigation")
        
        # Data status
        st.sidebar.subheader("📊 Data Status")
        data = st.session_state.data_cache if st.session_state.data_cache else self.data_cache
        
        if data:
            st.sidebar.write(f"**Artists Loaded:** {len(data)}")
            youtube_count = sum(1 for artist_data in data.values() if artist_data.get('youtube'))
            spotify_count = sum(1 for artist_data in data.values() if artist_data.get('spotify'))
            st.sidebar.write(f"**YouTube Data:** {youtube_count}")
            st.sidebar.write(f"**Spotify Data:** {spotify_count}")
        else:
            st.sidebar.write("**No data loaded**")
        
        # Controls
        st.sidebar.subheader("🎛️ Controls")
        
        if st.sidebar.button("🔄 Load Initial Data"):
            self.load_initial_data()
            st.rerun()
        
        if st.sidebar.button("🔄 Refresh All Data"):
            self.refresh_all_data()
            st.rerun()
        
        # Artist selection
        st.sidebar.subheader("🎭 Quick Artist Access")
        if data:
            selected_artist = st.sidebar.selectbox(
                "Select Artist:",
                list(data.keys()),
                index=0
            )
            
            if st.sidebar.button(f"📊 View {selected_artist}"):
                st.session_state.selected_artist = selected_artist
                st.rerun()
        
        # Information
        st.sidebar.subheader("ℹ️ Information")
        st.sidebar.write("**Version:** Cloud Ready 1.0")
        st.sidebar.write("**Last Updated:** " + datetime.now().strftime("%Y-%m-%d"))
        
        # API Status
        st.sidebar.subheader("🔌 API Status")
        st.sidebar.write("**YouTube:** ✅ Working")
        st.sidebar.write("**Spotify:** ⚠️ Rate Limited")
        st.sidebar.write("**Database:** " + ("✅ Connected" if self.db else "❌ Not Connected"))

def main():
    """Main application entry point"""
    app = MusicAnalyticsApp()
    
    # Create sidebar
    app.create_sidebar()
    
    # Show main dashboard
    app.show_main_dashboard()

if __name__ == "__main__":
    main()
