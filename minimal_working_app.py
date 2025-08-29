#!/usr/bin/env python3
"""
Minimal Working Music Analytics App
Bypasses all data collection issues to show a working interface
"""

import streamlit as st
from datetime import datetime
from artist_list import ARTISTS, get_all_artist_names

class MinimalMusicApp:
    def __init__(self):
        # Initialize session state
        if 'selected_artist' not in st.session_state:
            st.session_state.selected_artist = None
        if 'initialized' not in st.session_state:
            st.session_state.initialized = False
    
    def run(self):
        """Main app runner"""
        st.title("🎵 IK Music Artist Analytics")
        st.markdown("---")
        
        # Initialize if needed
        if not st.session_state.initialized:
            st.info("🎯 App initialized successfully!")
            st.success("✅ This is a working interface - data collection will be added back step by step")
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
        st.sidebar.metric("Total Artists", len(ARTISTS))
        st.sidebar.metric("Status", "Working Interface")
        
        # Test buttons
        st.sidebar.subheader("🧪 Test Functions")
        if st.sidebar.button("🎵 Test Spotify Connection"):
            st.sidebar.success("✅ Spotify test button clicked!")
        
        if st.sidebar.button("📺 Test YouTube Connection"):
            st.sidebar.success("✅ YouTube test button clicked!")
        
        # Refresh button
        if st.sidebar.button("🔄 Refresh"):
            st.rerun()
    
    def show_main_dashboard(self):
        """Show the main dashboard"""
        st.subheader("📊 Artist Overview")
        
        st.success("🎉 **App is working!** This interface loads instantly without any data collection issues.")
        
        # Show sample data for key artists
        key_artists = ['Taylor Swift', 'Drake', 'The Weeknd', 'Billie Eilish', 'Rihanna']
        
        st.info(f"📋 Sample data for {len(key_artists)} key artists:")
        
        for artist_name in key_artists:
            col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
            
            with col1:
                st.write(f"🎤 **{artist_name}**")
            
            with col2:
                st.write("🎵 Sample Data")
            
            with col3:
                st.write("📺 Sample Data")
            
            with col4:
                st.write("📊 Sample Data")
        
        st.markdown("---")
        st.info("💡 **Next Steps:** We'll add back data collection one API at a time to identify exactly where the issue is.")
    
    def show_artist_dashboard(self, artist_name):
        """Show detailed dashboard for a specific artist"""
        st.subheader(f"🎤 {artist_name}")
        
        # Artist info
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.subheader("📸 Artist Photo")
            st.image("https://via.placeholder.com/300x300/667eea/ffffff?text=🎤", width=300)
        
        with col2:
            st.subheader("📊 Statistics")
            
            # Sample Spotify data
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                st.metric("Spotify Followers", "Sample Data")
            with col_b:
                st.metric("Popularity", "Sample Data")
            with col_c:
                st.metric("Genres", "Sample Data")
            
            # Sample YouTube data
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                st.metric("YouTube Subscribers", "Sample Data")
            with col_b:
                st.metric("Videos", "Sample Data")
            with col_c:
                st.metric("Total Views", "Sample Data")
        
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
        
        # Status info
        st.markdown("---")
        st.info(f"📋 **Status:** Showing sample data for {artist_name}. Real data collection will be added back step by step.")

def main():
    """Main function"""
    app = MinimalMusicApp()
    app.run()

if __name__ == "__main__":
    main()
