#!/usr/bin/env python3
"""
IK Music Artist Analytics Platform - WORKING VERSION
Combines main app features with working YouTube data collection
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
import threading
from dotenv import load_dotenv
import urllib.parse
import random
import asyncio
import concurrent.futures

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
    
    .metric-card {
        background: rgba(255,255,255,0.1);
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.2);
    }
</style>
""", unsafe_allow_html=True)

class MusicAnalyticsApp:
    def __init__(self):
        self.collector = MusicDataCollector()
        self.data_cache = {}
        self.db = SupabaseIntegration()
        
        # Initialize session state
        if 'data_cache' not in st.session_state:
            st.session_state.data_cache = {}
        if 'selected_artist' not in st.session_state:
            st.session_state.selected_artist = None
        if 'initialized' not in st.session_state:
            st.session_state.initialized = False
    
    def collect_data_with_timeout(self, artist_name, data_type, timeout=8):
        """Collect data with a proper timeout using concurrent.futures"""
        try:
            with concurrent.futures.ThreadPoolExecutor() as executor:
                if data_type == 'spotify':
                    future = executor.submit(self.collector.collect_spotify_data, artist_name)
                elif data_type == 'youtube':
                    future = executor.submit(self.collector.collect_youtube_data, artist_name)
                else:
                    return None, "Invalid data type"
                
                try:
                    result = future.result(timeout=timeout)
                    return result, None
                except concurrent.futures.TimeoutError:
                    future.cancel()
                    return None, f"{data_type.title()} API call timed out after {timeout}s"
                except Exception as e:
                    return None, str(e)
        except Exception as e:
            return None, str(e)
    
    def initialize_app(self):
        """Initialize the app with working data collection"""
        st.info("🔄 Initializing app with working data collection...")
        
        # Load data for key artists quickly
        key_artists = ['Taylor Swift', 'Drake', 'The Weeknd', 'Billie Eilish', 'Rihanna']
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for i, artist_name in enumerate(key_artists):
            status_text.text(f"Loading {artist_name}...")
            
            try:
                # ALWAYS try YouTube first (we know this works)
                youtube_data = None
                try:
                    youtube_data = self.collector.collect_youtube_data(artist_name)
                    if youtube_data:
                        st.success(f"✅ {artist_name} YouTube: {youtube_data.get('subscriber_count', 0):,} subscribers")
                    else:
                        st.warning(f"⚠️ No YouTube data for {artist_name}")
                except Exception as e:
                    st.warning(f"⚠️ YouTube error for {artist_name}: {str(e)}")
                
                # Try Spotify with VERY conservative approach (only for first 2 artists)
                spotify_data = None
                if i < 2:  # Only try Spotify for first 2 artists to avoid rate limits
                    try:
                        # Add delay before Spotify calls
                        if i > 0:
                            time.sleep(5)  # 5 second delay between Spotify calls
                        
                        st.info(f"🎵 Attempting Spotify for {artist_name}...")
                        
                        # Use concurrent.futures with very short timeout
                        with concurrent.futures.ThreadPoolExecutor() as executor:
                            future = executor.submit(self.collector.collect_spotify_data, artist_name)
                            try:
                                spotify_data = future.result(timeout=5)  # Only 5 seconds!
                                if spotify_data:
                                    st.success(f"✅ {artist_name} Spotify: {spotify_data.get('followers', 0):,} followers")
                                else:
                                    st.warning(f"⚠️ No Spotify data for {artist_name}")
                            except concurrent.futures.TimeoutError:
                                future.cancel()
                                st.warning(f"⏰ {artist_name} Spotify: Timed out after 5s (rate limit?)")
                            except Exception as e:
                                if "rate" in str(e).lower() or "limit" in str(e).lower():
                                    st.warning(f"⏰ {artist_name} Spotify: Rate limited, stopping Spotify loading")
                                    break  # Stop trying Spotify if we hit rate limits
                                else:
                                    st.warning(f"⚠️ {artist_name} Spotify: {str(e)}")
                    except Exception as e:
                        st.warning(f"⚠️ Spotify error for {artist_name}: {str(e)}")
                else:
                    st.info(f"⏸️ Skipping Spotify for {artist_name} to avoid rate limits")
                
                # Update cache with whatever data we got (YouTube is priority)
                if youtube_data or spotify_data:
                    data = {
                        'spotify': spotify_data,
                        'youtube': youtube_data,
                        'last_updated': datetime.now()
                    }
                    self.data_cache[artist_name] = data
                    st.session_state.data_cache[artist_name] = data
                    st.success(f"✅ {artist_name} loaded successfully!")
                else:
                    st.error(f"❌ No data collected for {artist_name}")
                    
            except Exception as e:
                st.error(f"❌ General error for {artist_name}: {str(e)}")
            
            progress_bar.progress((i + 1) / len(key_artists))
        
        status_text.text("✅ Initialization complete!")
        st.success("🎉 App ready! Select an artist from the sidebar.")
        
        # Add note about Spotify loading
        if len(self.data_cache) > 0:
            spotify_count = sum(1 for data in self.data_cache.values() if data.get('spotify'))
            st.info(f"📊 Loaded {len(self.data_cache)} artists with YouTube data, {spotify_count} with Spotify data")
            if spotify_count < len(self.data_cache):
                st.info("💡 To load more Spotify data, use the refresh button in the sidebar")
    
    def run(self):
        """Main app runner"""
        st.title("🎵 IK Music Artist Analytics")
        st.markdown("---")
        
        # Initialize if needed
        if not st.session_state.initialized:
            self.initialize_app()
            st.session_state.initialized = True
        
        # Sidebar
        self.create_sidebar()
        
        # Main content
        if st.session_state.selected_artist:
            self.show_artist_dashboard(st.session_state.selected_artist)
        else:
            self.show_main_dashboard()
    
    def create_sidebar(self):
        """Create the sidebar with artist selection"""
        st.sidebar.title("🎵 Music Analytics")
        
        # Artist selection
        st.sidebar.subheader("Select Artist")
        artist_names = get_all_artist_names()
        
        selected = st.sidebar.selectbox(
            "Choose an artist:",
            artist_names,
            index=0 if not st.session_state.selected_artist else artist_names.index(st.session_state.selected_artist)
        )
        
        if selected != st.session_state.selected_artist:
            st.session_state.selected_artist = selected
            st.rerun()
        
        # Quick stats
        st.sidebar.subheader("📊 Quick Stats")
        working_count = len(self.data_cache)
        st.sidebar.metric("Loaded Artists", working_count)
        st.sidebar.metric("Total Artists", len(ARTISTS))
        
        # Refresh button
        if st.sidebar.button("🔄 Refresh Data"):
            st.session_state.initialized = False
            st.rerun()
        
        # Manual Spotify refresh for remaining artists
        if st.sidebar.button("🎵 Load More Spotify Data"):
            self.load_additional_spotify_data()
    
    def load_additional_spotify_data(self):
        """Load Spotify data for artists that don't have it yet"""
        st.info("🔄 Loading additional Spotify data...")
        
        # Find artists without Spotify data
        artists_needing_spotify = []
        for artist_name, data in self.data_cache.items():
            if not data.get('spotify'):
                artists_needing_spotify.append(artist_name)
        
        if not artists_needing_spotify:
            st.success("✅ All loaded artists already have Spotify data!")
            return
        
        st.info(f"🎵 Found {len(artists_needing_spotify)} artists needing Spotify data")
        
        # Load Spotify data for 2 artists at a time to avoid rate limits
        for i, artist_name in enumerate(artists_needing_spotify[:2]):  # Only 2 at a time
            try:
                # Add delay between calls
                if i > 0:
                    time.sleep(5)  # 5 second delay
                
                st.info(f"🎵 Loading Spotify data for {artist_name}...")
                
                with concurrent.futures.ThreadPoolExecutor() as executor:
                    future = executor.submit(self.collector.collect_spotify_data, artist_name)
                    try:
                        spotify_data = future.result(timeout=5)
                        if spotify_data:
                            # Update existing data
                            self.data_cache[artist_name]['spotify'] = spotify_data
                            st.session_state.data_cache[artist_name]['spotify'] = spotify_data
                            st.success(f"✅ {artist_name} Spotify: {spotify_data.get('followers', 0):,} followers")
                        else:
                            st.warning(f"⚠️ No Spotify data for {artist_name}")
                    except concurrent.futures.TimeoutError:
                        future.cancel()
                        st.warning(f"⏰ {artist_name} Spotify: Timed out after 5s")
                    except Exception as e:
                        if "rate" in str(e).lower() or "limit" in str(e).lower():
                            st.warning(f"⏰ {artist_name} Spotify: Rate limited, stopping")
                            break
                        else:
                            st.warning(f"⚠️ {artist_name} Spotify: {str(e)}")
                            
            except Exception as e:
                st.error(f"❌ Error loading Spotify for {artist_name}: {str(e)}")
        
        st.success("🎉 Additional Spotify loading complete!")
        st.rerun()
    
    def show_main_dashboard(self):
        """Show the main dashboard"""
        st.subheader("📊 Artist Overview")
        
        if not self.data_cache:
            st.info("🎯 No data loaded yet. The app is initializing...")
            return
        
        # Show summary of loaded artists
        working_artists = []
        for artist_name, data in self.data_cache.items():
            if data:
                spotify_followers = data.get('spotify', {}).get('followers', 0) if data.get('spotify') else 0
                youtube_subscribers = data.get('youtube', {}).get('subscriber_count', 0) if data.get('youtube') else 0
                
                working_artists.append({
                    'name': artist_name,
                    'spotify_followers': spotify_followers,
                    'youtube_subscribers': youtube_subscribers
                })
        
        if working_artists:
            st.success(f"✅ {len(working_artists)} artists loaded with data:")
            
            # Create a nice table
            for artist in working_artists:
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    st.write(f"🎤 **{artist['name']}**")
                
                with col2:
                    if artist['spotify_followers'] > 0:
                        st.write(f"🎵 {artist['spotify_followers']:,}")
                    else:
                        st.write("🎵 N/A")
                
                with col3:
                    if artist['youtube_subscribers'] > 0:
                        st.write(f"📺 {artist['youtube_subscribers']:,}")
                    else:
                        st.write("📺 N/A")
    
    def show_artist_dashboard(self, artist_name):
        """Show detailed dashboard for a specific artist"""
        st.subheader(f"🎤 {artist_name}")
        
        data = self.data_cache.get(artist_name)
        
        if not data:
            st.warning(f"⚠️ No data for {artist_name}")
            return
        
        # Artist info
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.subheader("📸 Artist Photo")
            st.image("https://via.placeholder.com/300x300/667eea/ffffff?text=🎤", width=300)
        
        with col2:
            st.subheader("📊 Statistics")
            
            # Spotify data
            if data.get('spotify'):
                spotify = data['spotify']
                col_a, col_b, col_c = st.columns(3)
                with col_a:
                    st.metric("Spotify Followers", f"{spotify.get('followers', 0):,}")
                with col_b:
                    st.metric("Popularity", f"{spotify.get('popularity', 0)}/100")
                with col_c:
                    st.metric("Genres", len(spotify.get('genres', [])))
            else:
                st.warning("⚠️ No Spotify data available")
            
            # YouTube data
            if data.get('youtube'):
                youtube = data['youtube']
                col_a, col_b, col_c = st.columns(3)
                with col_a:
                    st.metric("YouTube Subscribers", f"{youtube.get('subscriber_count', 0):,}")
                with col_b:
                    st.metric("Videos", f"{youtube.get('video_count', 0):,}")
                with col_c:
                    st.metric("Total Views", f"{youtube.get('view_count', 0):,}")
            else:
                st.warning("⚠️ No YouTube data available")
        
        # Social media links
        st.subheader("🔗 Social Media")
        artist_info = ARTISTS.get(artist_name, {})
        social_media = artist_info.get('social_media', {})
        
        col1, col2, col3, col4 = st.columns(4)
        
        if social_media.get('instagram'):
            with col1:
                st.button("📷 Instagram", key=f"ig_{artist_name}")
        
        if social_media.get('twitter'):
            with col2:
                st.button("🐦 Twitter", key=f"tw_{artist_name}")
        
        if social_media.get('facebook'):
            with col3:
                st.button("📘 Facebook", key=f"fb_{artist_name}")
        
        if social_media.get('youtube'):
            with col4:
                youtube_id = social_media['youtube']
                if youtube_id and youtube_id != "NEED_REAL_CHANNEL_ID":
                    st.button("📺 YouTube", key=f"yt_{artist_name}")
                else:
                    st.button("📺 YouTube (Broken)", key=f"yt_{artist_name}", disabled=True)

def main():
    """Main function"""
    app = MusicAnalyticsApp()
    app.run()

if __name__ == "__main__":
    main()
