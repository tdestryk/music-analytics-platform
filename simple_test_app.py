#!/usr/bin/env python3
"""
Simple Test App - Just YouTube Data
Shows the fixed YouTube channels without complex loading
"""

import streamlit as st
from artist_list import ARTISTS
from enhanced_data_collector import MusicDataCollector

# Page config
st.set_page_config(
    page_title="YouTube Test - Music Platform",
    page_icon="🎵",
    layout="wide"
)

st.title("🎵 YouTube Channel Test - Fixed Data")
st.markdown("---")

# Initialize collector
collector = MusicDataCollector()

# Test a few key artists
test_artists = ["The Weeknd", "Billie Eilish", "Rihanna", "Lady Gaga", "Bruno Mars", "Coldplay"]

for artist_name in test_artists:
    st.subheader(f"🎤 {artist_name}")
    
    # Get YouTube data
    try:
        youtube_data = collector.collect_youtube_data(artist_name)
        
        if youtube_data:
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Subscribers", f"{youtube_data.get('subscriber_count', 0):,}")
            
            with col2:
                st.metric("Videos", f"{youtube_data.get('video_count', 0):,}")
            
            with col3:
                st.metric("Total Views", f"{youtube_data.get('view_count', 0):,}")
            
            st.success(f"✅ Real data loaded for {artist_name}")
        else:
            st.error(f"❌ No YouTube data for {artist_name}")
            
    except Exception as e:
        st.error(f"❌ Error loading {artist_name}: {str(e)}")
    
    st.markdown("---")

# Show all working channels
st.subheader("📊 All Working YouTube Channels")
working_channels = []
broken_channels = []

for artist_name, artist_info in ARTISTS.items():
    youtube_id = artist_info.get('social_media', {}).get('youtube')
    
    if youtube_id and youtube_id != "NEED_REAL_CHANNEL_ID":
        try:
            youtube_data = collector.collect_youtube_data(artist_name)
            if youtube_data:
                working_channels.append({
                    'name': artist_name,
                    'subscribers': youtube_data.get('subscriber_count', 0),
                    'videos': youtube_data.get('video_count', 0)
                })
            else:
                broken_channels.append(artist_name)
        except:
            broken_channels.append(artist_name)
    else:
        broken_channels.append(artist_name)

# Display working channels
if working_channels:
    st.success(f"✅ {len(working_channels)} working channels:")
    for channel in working_channels:
        st.write(f"   {channel['name']}: {channel['subscribers']:,} subscribers")
else:
    st.warning("⚠️ No working channels found")

# Display broken channels
if broken_channels:
    st.warning(f"⚠️ {len(broken_channels)} channels need fixing:")
    for channel in broken_channels[:10]:  # Show first 10
        st.write(f"   {channel}")
    if len(broken_channels) > 10:
        st.write(f"   ... and {len(broken_channels) - 10} more")

st.markdown("---")
st.info("💡 This app shows only YouTube data to test our fixes without complex loading.")
