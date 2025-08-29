#!/usr/bin/env python3
"""
Fast Loading Music Analytics App
Loads YouTube data immediately, attempts Spotify in background
"""

import streamlit as st
import time
import threading
from datetime import datetime
from artist_list import ARTISTS, get_all_artist_names
from enhanced_data_collector import MusicDataCollector
from supabase_integration import SupabaseIntegration

class FastMusicApp:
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
        if 'spotify_loading' not in st.session_state:
            st.session_state.spotify_loading = False
    
    def load_youtube_data_fast(self):
        """Load YouTube data quickly without blocking"""
        st.info("🔄 Loading YouTube data for key artists...")
        
        key_artists = ['Taylor Swift', 'Drake', 'The Weeknd', 'Billie Eilish', 'Rihanna']
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        working_count = 0
        
        for i, artist_name in enumerate(key_artists):
            status_text.text(f"Loading {artist_name} YouTube...")
            
            try:
                # Load YouTube data (we know this works)
                youtube_data = self.collector.collect_youtube_data(artist_name)
                
                if youtube_data:
                    # Cache the data immediately
                    data = {
                        'spotify': None,  # Will be filled later
                        'youtube': youtube_data,
                        'last_updated': datetime.now()
                    }
                    
                    self.data_cache[artist_name] = data
                    st.session_state.data_cache[artist_name] = data
                    working_count += 1
                    
                    st.success(f"✅ {artist_name}: {youtube_data.get('subscriber_count', 0):,} subscribers")
                else:
                    st.warning(f"⚠️ No YouTube data for {artist_name}")
                    
            except Exception as e:
                st.error(f"❌ Error loading {artist_name}: {str(e)}")
            
            progress_bar.progress((i + 1) / len(key_artists))
        
        status_text.text("✅ YouTube loading complete!")
        st.success(f"🎉 Successfully loaded {working_count} artists with YouTube data!")
        
        return working_count
    
    def load_spotify_data_background(self):
        """Load Spotify data in background with smart rate limiting"""
        if st.session_state.spotify_loading:
            return
        
        # Check if we recently loaded Spotify data (implement cooldown)
        last_spotify_update = st.session_state.get('last_spotify_update')
        if last_spotify_update:
            time_since_update = (datetime.now() - last_spotify_update).total_seconds()
            if time_since_update < 300:  # 5 minute cooldown
                st.info(f"⏰ Spotify data updated {int(time_since_update)}s ago. Cooldown: {300-int(time_since_update)}s remaining.")
                return
        
        st.session_state.spotify_loading = True
        
        def background_spotify_loader():
            """Background thread for Spotify data collection with rate limiting"""
            try:
                st.info("🔄 Loading Spotify data with rate limiting (reduced frequency)...")
                
                # Only load Spotify data for 2-3 key artists to avoid rate limits
                key_artists = ['Taylor Swift', 'Drake']  # Reduced from 5 to 2
                
                for i, artist_name in enumerate(key_artists):
                    try:
                        # Add delay between API calls to respect rate limits
                        if i > 0:
                            time.sleep(3)  # Increased to 3 second delay between calls
                        
                        st.info(f"🎵 Loading Spotify data for {artist_name}...")
                        spotify_data = self.collector.collect_spotify_data(artist_name)
                        
                        if spotify_data:
                            # Update existing data
                            if artist_name in self.data_cache:
                                self.data_cache[artist_name]['spotify'] = spotify_data
                                st.session_state.data_cache[artist_name]['spotify'] = spotify_data
                                st.success(f"✅ {artist_name} Spotify: {spotify_data.get('followers', 0):,} followers")
                            else:
                                st.warning(f"⚠️ {artist_name} not in cache for Spotify update")
                        else:
                            st.warning(f"⚠️ No Spotify data for {artist_name}")
                            
                    except Exception as e:
                        if "rate" in str(e).lower() or "limit" in str(e).lower():
                            st.warning(f"⏰ {artist_name} Spotify: Rate limited, stopping Spotify loading")
                            break  # Stop trying if we hit rate limits
                        else:
                            st.warning(f"⚠️ {artist_name} Spotify: {str(e)}")
                
                # Mark when we last updated Spotify data
                st.session_state.last_spotify_update = datetime.now()
                st.success("🎉 Spotify loading complete!")
                
            except Exception as e:
                st.error(f"❌ Background Spotify loading error: {str(e)}")
            finally:
                st.session_state.spotify_loading = False
        
        # Start background thread
        thread = threading.Thread(target=background_spotify_loader)
        thread.daemon = True
        thread.start()
    
    def run(self):
        """Main app runner"""
        st.title("🎵 IK Music Artist Analytics")
        st.markdown("---")
        
        # Initialize if needed
        if not st.session_state.initialized:
            # Load YouTube data first (fast)
            self.load_youtube_data_fast()
            
            # Mark as initialized
            st.session_state.initialized = True
            
            # Start Spotify loading in background
            self.load_spotify_data_background()
        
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
        
        # Spotify loading status
        if st.session_state.spotify_loading:
            st.sidebar.info("🔄 Loading Spotify data...")
        else:
            spotify_count = sum(1 for data in self.data_cache.values() if data.get('spotify'))
            st.sidebar.metric("Spotify Data", spotify_count)
            
            # Show last update time
            last_update = st.session_state.get('last_spotify_update')
            if last_update:
                time_since = (datetime.now() - last_update).total_seconds()
                if time_since < 60:
                    st.sidebar.info(f"⏰ Updated {int(time_since)}s ago")
                elif time_since < 3600:
                    st.sidebar.info(f"⏰ Updated {int(time_since/60)}m ago")
                else:
                    st.sidebar.info(f"⏰ Updated {int(time_since/3600)}h ago")
        
        # Refresh button
        if st.sidebar.button("🔄 Refresh Data"):
            st.session_state.initialized = False
            st.session_state.spotify_loading = False
            st.rerun()
        
        # Manual Spotify refresh (only when not already loading)
        if not st.session_state.spotify_loading:
            if st.sidebar.button("🎵 Refresh Spotify Data"):
                st.session_state.spotify_loading = False
                self.load_spotify_data_background()
        else:
            st.sidebar.info("🔄 Spotify loading in progress...")
    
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
                        st.write("🎵 Loading...")
                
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
                st.warning("⚠️ Spotify data loading in background...")
            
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
    app = FastMusicApp()
    app.run()

if __name__ == "__main__":
    main()
