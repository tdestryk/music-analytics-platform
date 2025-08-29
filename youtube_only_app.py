#!/usr/bin/env python3
"""
YouTube-Only Music Analytics App
Focuses on working YouTube data without Spotify rate limit issues
"""

import streamlit as st
from artist_list import ARTISTS, get_all_artist_names
from enhanced_data_collector import MusicDataCollector
from datetime import datetime

# Page config
st.set_page_config(
    page_title="YouTube Music Analytics",
    page_icon="📺",
    layout="wide"
)

st.title("📺 YouTube Music Analytics")
st.markdown("---")

# Initialize collector
collector = MusicDataCollector()

# Initialize session state
if 'youtube_cache' not in st.session_state:
    st.session_state.youtube_cache = {}

if 'selected_artist' not in st.session_state:
    st.session_state.selected_artist = None

def load_youtube_data():
    """Load YouTube data for key artists"""
    st.info("🔄 Loading YouTube data for key artists...")
    
    # Focus on artists we know work
    key_artists = ['Taylor Swift', 'Drake', 'The Weeknd', 'Billie Eilish', 'Rihanna', 'Lady Gaga', 'Bruno Mars', 'Coldplay']
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    working_count = 0
    
    for i, artist_name in enumerate(key_artists):
        status_text.text(f"Loading {artist_name}...")
        
        try:
            youtube_data = collector.collect_youtube_data(artist_name)
            
            if youtube_data:
                # Cache the data
                st.session_state.youtube_cache[artist_name] = youtube_data
                working_count += 1
                
                # Show success with real data
                st.success(f"✅ {artist_name}: {youtube_data.get('subscriber_count', 0):,} subscribers")
            else:
                st.warning(f"⚠️ No YouTube data for {artist_name}")
                
        except Exception as e:
            st.error(f"❌ Error loading {artist_name}: {str(e)}")
        
        progress_bar.progress((i + 1) / len(key_artists))
    
    status_text.text("✅ Loading complete!")
    st.success(f"🎉 Successfully loaded {working_count} artists with real YouTube data!")
    
    return working_count

def show_youtube_summary():
    """Show summary of all working YouTube channels"""
    st.subheader("📊 YouTube Data Summary")
    
    if not st.session_state.youtube_cache:
        st.warning("⚠️ No YouTube data loaded yet")
        return
    
    working_artists = []
    for artist_name, data in st.session_state.youtube_cache.items():
        if data and data.get('subscriber_count'):
            working_artists.append({
                'name': artist_name,
                'subscribers': data['subscriber_count'],
                'videos': data.get('video_count', 0),
                'views': data.get('view_count', 0)
            })
    
    if working_artists:
        st.success(f"✅ {len(working_artists)} artists with real YouTube data:")
        
        # Sort by subscribers
        top_artists = sorted(working_artists, key=lambda x: x['subscribers'], reverse=True)
        
        # Create a nice table
        for i, artist in enumerate(top_artists):
            col1, col2, col3, col4 = st.columns([3, 2, 2, 2])
            
            with col1:
                if i == 0:
                    st.write(f"🥇 **{artist['name']}**")
                elif i == 1:
                    st.write(f"🥈 **{artist['name']}**")
                elif i == 2:
                    st.write(f"🥉 **{artist['name']}**")
                else:
                    st.write(f"🎤 **{artist['name']}**")
            
            with col2:
                st.write(f"👥 {artist['subscribers']:,}")
            
            with col3:
                st.write(f"🎬 {artist['videos']:,}")
            
            with col4:
                st.write(f"👀 {artist['views']:,}")
        
        st.markdown("---")
        
        # Show some stats
        total_subscribers = sum(artist['subscribers'] for artist in working_artists)
        total_videos = sum(artist['videos'] for artist in working_artists)
        total_views = sum(artist['views'] for artist in working_artists)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Subscribers", f"{total_subscribers:,}")
        with col2:
            st.metric("Total Videos", f"{total_videos:,}")
        with col3:
            st.metric("Total Views", f"{total_views:,}")
    else:
        st.warning("⚠️ No working YouTube channels found")

def show_artist_detail(artist_name):
    """Show detailed view for a specific artist"""
    st.subheader(f"🎤 {artist_name}")
    
    youtube_data = st.session_state.youtube_cache.get(artist_name)
    
    if not youtube_data:
        st.warning(f"⚠️ No YouTube data for {artist_name}")
        return
    
    # Artist info
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("📸 Artist Photo")
        st.image("https://via.placeholder.com/300x300/667eea/ffffff?text=🎤", width=300)
    
    with col2:
        st.subheader("📺 YouTube Statistics")
        
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            st.metric("Subscribers", f"{youtube_data.get('subscriber_count', 0):,}")
        with col_b:
            st.metric("Videos", f"{youtube_data.get('video_count', 0):,}")
        with col_c:
            st.metric("Total Views", f"{youtube_data.get('view_count', 0):,}")
        
        # Show recent videos if available
        if youtube_data.get('recent_videos'):
            st.subheader("🎬 Recent Videos")
            for video in youtube_data['recent_videos'][:3]:
                st.write(f"• {video.get('title', 'Unknown')} - {video.get('view_count', 0):,} views")
    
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
    """Main app function"""
    
    # Sidebar
    st.sidebar.title("📺 YouTube Analytics")
    
    # Load data button
    if st.sidebar.button("🔄 Load YouTube Data"):
        load_youtube_data()
    
    # Artist selection
    if st.session_state.youtube_cache:
        st.sidebar.subheader("Select Artist")
        artist_names = list(st.session_state.youtube_cache.keys())
        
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
        working_count = len(st.session_state.youtube_cache)
        st.sidebar.metric("Working Channels", working_count)
        st.sidebar.metric("Total Artists", len(ARTISTS))
    
    # Main content
    if not st.session_state.youtube_cache:
        st.info("🎯 Click 'Load YouTube Data' to get started!")
        st.markdown("""
        ### What this app will show:
        - ✅ **Real YouTube subscriber counts** (no more placeholders!)
        - ✅ **Video counts and view totals**
        - ✅ **Working channels** we've fixed
        - ✅ **Artist dashboards** with real data
        
        ### Artists that should work:
        - Taylor Swift, Drake, The Weeknd
        - Billie Eilish, Rihanna, Lady Gaga
        - Bruno Mars, Coldplay, and many more!
        """)
    else:
        if st.session_state.selected_artist:
            show_artist_detail(st.session_state.selected_artist)
        else:
            show_youtube_summary()

if __name__ == "__main__":
    main()
