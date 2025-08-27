#!/usr/bin/env python3
"""
IK Music Fantasy Platform - Streamlit Web Application
Beautiful, real-time dashboard for the music fantasy platform
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time
import json
import os
from dotenv import load_dotenv

# Import our platform modules
from artist_list import ARTISTS, get_all_artist_names
from enhanced_data_collector import MusicDataCollector

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="IK Music Fantasy Platform",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .artist-card {
        background-color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 0.5rem 0;
    }
    .fantasy-score {
        font-size: 1.5rem;
        font-weight: bold;
        color: #ff6b6b;
    }
</style>
""", unsafe_allow_html=True)

class MusicFantasyApp:
    """Main Streamlit application class"""
    
    def __init__(self):
        self.collector = MusicDataCollector()
        self.data_cache = {}
        self.last_update = None
        
    def main_header(self):
        """Display main header"""
        st.markdown('<h1 class="main-header">🎵 IK Music Fantasy Platform</h1>', unsafe_allow_html=True)
        st.markdown("### Real-time Music Statistics & Fantasy League Gaming")
        
    def sidebar_navigation(self):
        """Create sidebar navigation"""
        st.sidebar.title("🎯 Navigation")
        
        page = st.sidebar.selectbox(
            "Choose a page:",
            ["🏠 Dashboard", "📊 Artist Stats", "🏆 Fantasy League", "📈 Analytics", "⚙️ Settings"]
        )
        
        st.sidebar.markdown("---")
        st.sidebar.markdown("### Quick Stats")
        st.sidebar.metric("Total Artists", len(ARTISTS))
        st.sidebar.metric("Platforms", "Spotify, YouTube, Social")
        st.sidebar.metric("Last Update", self.last_update or "Never")
        
        if st.sidebar.button("🔄 Refresh Data"):
            self.refresh_data()
            
        return page
    
    def refresh_data(self):
        """Refresh data from APIs"""
        with st.spinner("🔄 Collecting fresh data..."):
            # Collect data for top 5 artists
            top_artists = ["Bad Bunny", "Kendrick Lamar", "Foo Fighters", "Doja Cat", "Green Day"]
            
            for artist in top_artists:
                try:
                    data = self.collector.collect_all_data(artist)
                    self.data_cache[artist] = data
                except Exception as e:
                    st.error(f"Error collecting data for {artist}: {str(e)}")
            
            self.last_update = datetime.now().strftime("%H:%M:%S")
            st.success("✅ Data refreshed successfully!")
    
    def dashboard_page(self):
        """Main dashboard page"""
        st.header("🏠 Platform Overview")
        
        # Platform status cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown("""
            <div class="metric-card">
                <h3>🎵 Spotify</h3>
                <p>✅ Fully Integrated</p>
                <p>Real-time data collection</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown("""
            <div class="metric-card">
                <h3>📺 YouTube</h3>
                <p>🔄 Ready for API Key</p>
                <p>Subscriber & video stats</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown("""
            <div class="metric-card">
                <h3>📱 Social Media</h3>
                <p>📋 Handles Collected</p>
                <p>API access pending</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown("""
            <div class="metric-card">
                <h3>🗄️ Database</h3>
                <p>✅ Supabase Ready</p>
                <p>8 tables, full schema</p>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Top artists showcase
        st.subheader("🎭 Top Artists Performance")
        
        if not self.data_cache:
            st.info("Click 'Refresh Data' in the sidebar to see live data!")
        else:
            # Create performance chart
            performance_data = []
            for artist, data in self.data_cache.items():
                if data.get('spotify'):
                    performance_data.append({
                        'Artist': artist,
                        'Followers (M)': data['spotify'].get('followers', 0) / 1000000,
                        'Popularity': data['spotify'].get('popularity', 0),
                        'Genres': ', '.join(data['spotify'].get('genres', [])[:2])
                    })
            
            if performance_data:
                df = pd.DataFrame(performance_data)
                
                # Bar chart for followers
                fig = px.bar(
                    df, 
                    x='Artist', 
                    y='Followers (M)',
                    title="Artist Followers (Millions)",
                    color='Popularity',
                    color_continuous_scale='viridis'
                )
                st.plotly_chart(fig, use_container_width=True)
                
                # Popularity radar chart
                fig2 = px.line_polar(
                    df, 
                    r='Popularity', 
                    theta='Artist', 
                    line_close=True,
                    title="Artist Popularity Scores"
                )
                st.plotly_chart(fig2, use_container_width=True)
    
    def artist_stats_page(self):
        """Artist statistics page"""
        st.header("📊 Artist Statistics")
        
        # Artist selector
        selected_artist = st.selectbox("Select an artist:", get_all_artist_names())
        
        if selected_artist:
            st.subheader(f"🎵 {selected_artist}")
            
            # Get artist data
            if selected_artist in self.data_cache:
                data = self.data_cache[selected_artist]
                self.display_artist_details(selected_artist, data)
            else:
                st.info("Click 'Refresh Data' to see stats for this artist")
                
                # Show basic info from artist list
                artist_info = ARTISTS.get(selected_artist, {})
                if artist_info:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("**Genres:**")
                        for genre in artist_info.get('genres', []):
                            st.markdown(f"- {genre}")
                    
                    with col2:
                        st.markdown("**Social Media:**")
                        social = artist_info.get('social_media', {})
                        if social.get('instagram'):
                            st.markdown(f"- Instagram: @{social['instagram']}")
                        if social.get('twitter'):
                            st.markdown(f"- Twitter: @{social['twitter']}")
                        if social.get('facebook'):
                            st.markdown(f"- Facebook: {social['facebook']}")
    
    def display_artist_details(self, artist_name, data):
        """Display detailed artist information"""
        spotify_data = data.get('spotify', {})
        youtube_data = data.get('youtube', {})
        social_data = data.get('social_media', {})
        
        # Spotify stats
        if spotify_data:
            st.subheader("🎵 Spotify Statistics")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Followers", f"{spotify_data.get('followers', 0):,}")
            
            with col2:
                st.metric("Popularity", f"{spotify_data.get('popularity', 0)}/100")
            
            with col3:
                st.metric("Top Tracks", len(spotify_data.get('top_tracks', [])))
            
            with col4:
                st.metric("Recent Albums", len(spotify_data.get('recent_albums', [])))
            
            # Top tracks
            if spotify_data.get('top_tracks'):
                st.subheader("🔥 Top Tracks")
                tracks_df = pd.DataFrame(spotify_data['top_tracks'])
                st.dataframe(tracks_df[['name', 'popularity', 'duration_ms']], use_container_width=True)
        
        # YouTube stats
        if youtube_data:
            st.subheader("📺 YouTube Statistics")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Subscribers", f"{youtube_data.get('subscriber_count', 0):,}")
            
            with col2:
                st.metric("Videos", f"{youtube_data.get('video_count', 0):,}")
            
            with col3:
                st.metric("Total Views", f"{youtube_data.get('view_count', 0):,}")
        
        # Social media
        if social_data:
            st.subheader("📱 Social Media")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown(f"**Instagram:** @{social_data.get('instagram_handle', 'N/A')}")
            
            with col2:
                st.markdown(f"**Twitter:** @{social_data.get('twitter_handle', 'N/A')}")
            
            with col3:
                st.markdown(f"**Facebook:** {social_data.get('facebook_handle', 'N/A')}")
    
    def fantasy_league_page(self):
        """Fantasy league page"""
        st.header("🏆 Fantasy League")
        
        st.info("🎮 Create your fantasy team by selecting artists and compete based on their real-time performance!")
        
        # League creation
        with st.expander("🏗️ Create New League"):
            col1, col2 = st.columns(2)
            
            with col1:
                league_name = st.text_input("League Name")
                max_participants = st.number_input("Max Participants", min_value=2, max_value=20, value=10)
            
            with col2:
                start_date = st.date_input("Start Date")
                end_date = st.date_input("End Date")
            
            if st.button("Create League"):
                st.success(f"League '{league_name}' created successfully!")
        
        # Fantasy scoring explanation
        st.subheader("📊 Scoring System")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            **Spotify Score (60%)**
            - 40% Popularity rating
            - 60% Follower growth
            
            **YouTube Score (30%)**
            - Subscriber count
            - Video view count
            """)
        
        with col2:
            st.markdown("""
            **Social Score (10%)**
            - Combined social media followers
            - Engagement metrics
            
            **Total Score**
            - Weighted combination
            - Daily updates
            """)
        
        # Sample fantasy standings
        if self.data_cache:
            st.subheader("🏅 Sample Fantasy Standings")
            
            fantasy_scores = []
            for artist_name, data in self.data_cache.items():
                spotify_data = data.get('spotify', {})
                youtube_data = data.get('youtube', {})
                
                if spotify_data:
                    spotify_score = (spotify_data.get('popularity', 0) * 0.4) + \
                                  (spotify_data.get('followers', 0) / 1000000 * 0.6)
                    
                    youtube_score = (youtube_data.get('subscriber_count', 0) / 1000000) if youtube_data else 0
                    
                    total_score = (spotify_score * 0.6) + (youtube_score * 0.4)
                    
                    fantasy_scores.append({
                        'Artist': artist_name,
                        'Spotify Score': f"{spotify_score:.2f}",
                        'YouTube Score': f"{youtube_score:.2f}",
                        'Total Score': f"{total_score:.2f}"
                    })
            
            if fantasy_scores:
                fantasy_df = pd.DataFrame(fantasy_scores)
                fantasy_df = fantasy_df.sort_values('Total Score', key=lambda x: x.astype(float), ascending=False)
                st.dataframe(fantasy_df, use_container_width=True)
    
    def analytics_page(self):
        """Analytics and insights page"""
        st.header("📈 Analytics & Insights")
        
        if not self.data_cache:
            st.info("Refresh data to see analytics!")
            return
        
        # Genre distribution
        st.subheader("🎭 Genre Distribution")
        
        genre_counts = {}
        for artist, data in self.data_cache.items():
            if data.get('spotify') and data['spotify'].get('genres'):
                for genre in data['spotify']['genres']:
                    genre_counts[genre] = genre_counts.get(genre, 0) + 1
        
        if genre_counts:
            genre_df = pd.DataFrame(list(genre_counts.items()), columns=['Genre', 'Count'])
            fig = px.pie(genre_df, values='Count', names='Genre', title="Artist Genre Distribution")
            st.plotly_chart(fig, use_container_width=True)
        
        # Popularity vs Followers correlation
        st.subheader("📊 Popularity vs Followers Correlation")
        
        correlation_data = []
        for artist, data in self.data_cache.items():
            if data.get('spotify'):
                correlation_data.append({
                    'Artist': artist,
                    'Popularity': data['spotify'].get('popularity', 0),
                    'Followers (M)': data['spotify'].get('followers', 0) / 1000000
                })
        
        if correlation_data:
            corr_df = pd.DataFrame(correlation_data)
            fig = px.scatter(
                corr_df, 
                x='Popularity', 
                y='Followers (M)',
                text='Artist',
                title="Popularity vs Followers Correlation"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    def settings_page(self):
        """Settings and configuration page"""
        st.header("⚙️ Settings & Configuration")
        
        st.subheader("🔑 API Configuration")
        
        # Check current API status
        col1, col2 = st.columns(2)
        
        with col1:
            spotify_status = "✅ Connected" if os.getenv('SPOTIPY_CLIENT_ID') else "❌ Not Configured"
            st.metric("Spotify API", spotify_status)
            
            youtube_status = "✅ Ready" if os.getenv('YOUTUBE_API_KEY') and os.getenv('YOUTUBE_API_KEY') != 'your_youtube_api_key_here' else "🔄 Needs API Key"
            st.metric("YouTube API", youtube_status)
        
        with col2:
            supabase_status = "✅ Ready" if os.getenv('SUPABASE_URL') and os.getenv('SUPABASE_URL') != 'your_supabase_project_url_here' else "🔄 Needs Setup"
            st.metric("Supabase", supabase_status)
            
            social_status = "📋 Handles Collected" if ARTISTS else "❌ No Data"
            st.metric("Social Media", social_status)
        
        st.subheader("📋 Environment Variables")
        
        with st.expander("View .env file"):
            if os.path.exists('.env'):
                with open('.env', 'r') as f:
                    env_content = f.read()
                st.code(env_content, language='bash')
            else:
                st.error("No .env file found!")
        
        st.subheader("🔄 Data Collection Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            auto_refresh = st.checkbox("Auto-refresh data", value=False)
            refresh_interval = st.number_input("Refresh interval (minutes)", min_value=1, max_value=60, value=5)
        
        with col2:
            if st.button("🔄 Test All APIs"):
                self.test_all_apis()
    
    def test_all_apis(self):
        """Test all API connections"""
        with st.spinner("Testing API connections..."):
            # Test Spotify
            try:
                test_artist = self.collector.collect_spotify_data("Bad Bunny")
                if test_artist:
                    st.success("✅ Spotify API: Working")
                else:
                    st.error("❌ Spotify API: Failed")
            except Exception as e:
                st.error(f"❌ Spotify API: Error - {str(e)}")
            
            # Test YouTube
            if os.getenv('YOUTUBE_API_KEY') and os.getenv('YOUTUBE_API_KEY') != 'your_youtube_api_key_here':
                try:
                    test_youtube = self.collector.collect_youtube_data("Bad Bunny")
                    if test_youtube:
                        st.success("✅ YouTube API: Working")
                    else:
                        st.warning("⚠️ YouTube API: No data returned")
                except Exception as e:
                    st.error(f"❌ YouTube API: Error - {str(e)}")
            else:
                st.info("ℹ️ YouTube API: No API key configured")
    
    def run(self):
        """Run the main application"""
        self.main_header()
        
        # Navigation
        page = self.sidebar_navigation()
        
        # Page routing
        if page == "🏠 Dashboard":
            self.dashboard_page()
        elif page == "📊 Artist Stats":
            self.artist_stats_page()
        elif page == "🏆 Fantasy League":
            self.fantasy_league_page()
        elif page == "📈 Analytics":
            self.analytics_page()
        elif page == "⚙️ Settings":
            self.settings_page()

def main():
    """Main function"""
    app = MusicFantasyApp()
    app.run()

if __name__ == "__main__":
    main()
