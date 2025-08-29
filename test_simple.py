#!/usr/bin/env python3
"""
Simple test script to verify basic functionality
"""

import os
import sys
from datetime import datetime

def test_basic_functionality():
    """Test basic functionality without Streamlit"""
    print("🧪 Testing basic functionality...")
    
    # Test 1: Basic Python
    print("✅ Python is working")
    
    # Test 2: Environment variables
    spotify_id = os.getenv('SPOTIPY_CLIENT_ID') or os.getenv('SPOTIFY_CLIENT_ID')
    youtube_key = os.getenv('YOUTUBE_API_KEY')
    supabase_url = os.getenv('SUPABASE_URL')
    
    print(f"✅ Environment check:")
    print(f"   Spotify ID: {'✅ Set' if spotify_id else '❌ Missing'}")
    print(f"   YouTube Key: {'✅ Set' if youtube_key else '❌ Missing'}")
    print(f"   Supabase URL: {'✅ Set' if supabase_url else '❌ Missing'}")
    
    # Test 3: Import test
    try:
        from artist_list import ARTISTS, get_all_artist_names
        print("✅ Artist list imports successfully")
        print(f"   Total artists: {len(ARTISTS)}")
        print(f"   Sample artists: {list(ARTISTS.keys())[:3]}")
    except Exception as e:
        print(f"❌ Artist list import failed: {e}")
    
    # Test 4: Data collector test
    try:
        from enhanced_data_collector import MusicDataCollector
        print("✅ Data collector imports successfully")
        
        # Test initialization
        collector = MusicDataCollector()
        print("✅ Data collector initialized")
        
        # Test YouTube data collection for one artist
        print("🧪 Testing YouTube data collection...")
        youtube_data = collector.collect_youtube_data('Taylor Swift')
        if youtube_data:
            print(f"✅ YouTube data collected: {youtube_data.get('subscriber_count', 0):,} subscribers")
        else:
            print("⚠️ No YouTube data returned")
            
    except Exception as e:
        print(f"❌ Data collector test failed: {e}")
    
    # Test 5: Supabase test
    try:
        from supabase_integration import SupabaseIntegration
        print("✅ Supabase integration imports successfully")
        
        # Test initialization
        db = SupabaseIntegration()
        print("✅ Supabase client initialized")
        
    except Exception as e:
        print(f"❌ Supabase test failed: {e}")
    
    print("\n🎉 Basic functionality test complete!")
    print(f"Timestamp: {datetime.now()}")

if __name__ == "__main__":
    test_basic_functionality()
