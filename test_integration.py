#!/usr/bin/env python3
"""
Comprehensive integration test for the Music Fantasy Platform
"""

import os
from dotenv import load_dotenv
from enhanced_data_collector import MusicDataCollector
from artist_list import get_all_artist_names

# Load environment variables
load_dotenv()

def test_environment():
    """Test if environment variables are properly set"""
    print("🔧 Testing Environment Variables")
    print("=" * 40)
    
    spotify_id = os.getenv('SPOTIPY_CLIENT_ID') or os.getenv('SPOTIFY_CLIENT_ID')
    spotify_secret = os.getenv('SPOTIPY_CLIENT_SECRET') or os.getenv('SPOTIFY_CLIENT_SECRET')
    youtube_key = os.getenv('YOUTUBE_API_KEY')
    
    print(f"Spotify Client ID: {'✅ Set' if spotify_id and spotify_id != 'your_spotify_client_id_here' else '❌ Not set'}")
    print(f"Spotify Client Secret: {'✅ Set' if spotify_secret and spotify_secret != 'your_spotify_client_secret_here' else '❌ Not set'}")
    print(f"YouTube API Key: {'✅ Set' if youtube_key and youtube_key != 'your_youtube_api_key_here' else '❌ Not set'}")
    
    return bool(spotify_id and spotify_secret and spotify_id != 'your_spotify_client_id_here')

def test_data_collector():
    """Test the data collector initialization"""
    print("\n🎵 Testing Data Collector")
    print("=" * 40)
    
    try:
        collector = MusicDataCollector()
        print("✅ Data collector initialized successfully")
        
        print(f"Spotify client: {'✅ Available' if collector.spotify_client else '❌ Not available'}")
        print(f"YouTube API key: {'✅ Available' if collector.youtube_api_key else '❌ Not available'}")
        
        return collector
    except Exception as e:
        print(f"❌ Data collector initialization failed: {str(e)}")
        return None

def test_spotify_collection(collector):
    """Test Spotify data collection"""
    print("\n🎵 Testing Spotify Data Collection")
    print("=" * 40)
    
    if not collector or not collector.spotify_client:
        print("❌ Spotify client not available")
        return False
    
    try:
        # Test with Taylor Swift
        data = collector.collect_spotify_data('Taylor Swift')
        if data:
            print(f"✅ Spotify data collected successfully")
            print(f"   Artist: {data.get('name', 'Unknown')}")
            print(f"   Followers: {data.get('followers', 0):,}")
            print(f"   Popularity: {data.get('popularity', 0)}")
            print(f"   Top tracks: {len(data.get('top_tracks', []))}")
            return True
        else:
            print("❌ No Spotify data collected")
            return False
    except Exception as e:
        print(f"❌ Spotify collection error: {str(e)}")
        return False

def test_youtube_collection(collector):
    """Test YouTube data collection"""
    print("\n📺 Testing YouTube Data Collection")
    print("=" * 40)
    
    if not collector:
        print("❌ Collector not available")
        return False
    
    try:
        # Test with Taylor Swift
        data = collector.collect_youtube_data('Taylor Swift')
        if data:
            print(f"✅ YouTube data collected successfully")
            print(f"   Channel: {data.get('channel_name', 'Unknown')}")
            print(f"   Subscribers: {data.get('subscriber_count', 0):,}")
            print(f"   Videos: {data.get('video_count', 0)}")
            print(f"   Views: {data.get('view_count', 0):,}")
            return True
        else:
            print("❌ No YouTube data collected")
            return False
    except Exception as e:
        print(f"❌ YouTube collection error: {str(e)}")
        return False

def test_comprehensive_collection(collector):
    """Test comprehensive data collection"""
    print("\n🔄 Testing Comprehensive Data Collection")
    print("=" * 40)
    
    if not collector:
        print("❌ Collector not available")
        return False
    
    try:
        # Test with a few artists
        test_artists = ['Taylor Swift', 'Drake', 'Bad Bunny']
        success_count = 0
        
        for artist in test_artists:
            print(f"   Testing {artist}...")
            try:
                data = collector.collect_comprehensive_artist_data(artist)
                if data:
                    sources = data.get('data_sources', [])
                    print(f"   ✅ {artist}: {', '.join(sources)}")
                    success_count += 1
                else:
                    print(f"   ❌ {artist}: No data")
            except Exception as e:
                print(f"   ❌ {artist}: Error - {str(e)}")
        
        print(f"\n   Overall: {success_count}/{len(test_artists)} artists successful")
        return success_count > 0
        
    except Exception as e:
        print(f"❌ Comprehensive collection error: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("🎵 Music Fantasy Platform - Integration Test")
    print("=" * 60)
    
    # Test environment
    env_ok = test_environment()
    
    if not env_ok:
        print("\n❌ Environment not properly configured")
        print("   Please check your .env file")
        return
    
    # Test data collector
    collector = test_data_collector()
    if not collector:
        print("\n❌ Data collector failed to initialize")
        return
    
    # Test individual services
    spotify_ok = test_spotify_collection(collector)
    youtube_ok = test_youtube_collection(collector)
    
    # Test comprehensive collection
    comprehensive_ok = test_comprehensive_collection(collector)
    
    # Summary
    print("\n📊 Test Summary")
    print("=" * 40)
    print(f"Environment: {'✅ OK' if env_ok else '❌ Failed'}")
    print(f"Data Collector: {'✅ OK' if collector else '❌ Failed'}")
    print(f"Spotify: {'✅ OK' if spotify_ok else '❌ Failed'}")
    print(f"YouTube: {'✅ OK' if youtube_ok else '❌ Failed'}")
    print(f"Comprehensive: {'✅ OK' if comprehensive_ok else '❌ Failed'}")
    
    if all([env_ok, collector, spotify_ok, youtube_ok, comprehensive_ok]):
        print("\n🎉 All tests passed! Your platform is ready to go!")
    else:
        print("\n⚠️  Some tests failed. Check the output above for details.")

if __name__ == "__main__":
    main()
