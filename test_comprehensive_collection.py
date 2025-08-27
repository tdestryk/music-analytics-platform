#!/usr/bin/env python3
"""
Test Comprehensive Data Collection
Demonstrates integration of Spotify, YouTube, and MusicBrainz data
"""

import os
import json
from datetime import datetime
from dotenv import load_dotenv
from enhanced_data_collector import MusicDataCollector

# Load environment variables
load_dotenv()

def test_comprehensive_collection():
    """Test the comprehensive data collection system"""
    print("🎵 Testing Comprehensive Data Collection")
    print("=" * 60)
    
    # Initialize the collector (no parameters needed)
    collector = MusicDataCollector()
    
    # Test with a few artists from your list
    test_artists = [
        {
            "name": "Bad Bunny",
            "spotify_id": "4q3ewBCX7sLwd24euuV69X",
            "youtube_channel_id": "UCmBA_wu8xGg1mOkFM71gKTA"
        },
        {
            "name": "Taylor Swift",
            "spotify_id": "06HL4z0CvFAxyc27GXpf02",
            "youtube_channel_id": "UCqECaJ8Gagnn7YCbkWzW9lA"
        }
    ]
    
    for artist in test_artists:
        print(f"\n🔍 Testing comprehensive collection for: {artist['name']}")
        print("-" * 50)
        
        try:
            # Collect comprehensive data
            comprehensive_data = collector.collect_comprehensive_artist_data(
                artist_name=artist['name'],
                spotify_id=artist['spotify_id'],
                youtube_channel_id=artist['youtube_channel_id']
            )
            
            if comprehensive_data:
                print(f"✅ Successfully collected data for {artist['name']}")
                print(f"   📊 Data sources: {', '.join(comprehensive_data['data_sources'])}")
                
                # Show what we collected from each source
                if 'spotify' in comprehensive_data:
                    spotify = comprehensive_data['spotify']
                    print(f"   🎵 Spotify: {spotify.get('followers', 'N/A')} followers, {len(spotify.get('top_tracks', []))} top tracks")
                
                if 'youtube' in comprehensive_data:
                    youtube = comprehensive_data['youtube']
                    print(f"   📺 YouTube: {youtube.get('subscriber_count', 'N/A')} subscribers, {youtube.get('video_count', 'N/A')} videos")
                
                if 'musicbrainz' in comprehensive_data:
                    musicbrainz = comprehensive_data['musicbrainz']
                    print(f"   🗃️  MusicBrainz: {musicbrainz.get('total_releases', 'N/A')} releases, {musicbrainz.get('total_recordings', 'N/A')} recordings")
                    print(f"      🌍 Country: {musicbrainz.get('country', 'N/A')}")
                    print(f"      🏷️  Tags: {len(musicbrainz.get('musicbrainz_tags', []))}")
                    print(f"      🎭 Genres: {len(musicbrainz.get('musicbrainz_genres', []))}")
                
                if 'social_media' in comprehensive_data:
                    social = comprehensive_data['social_media']
                    print(f"   📱 Social Media: Instagram, Twitter, Facebook data collected")
                
                # Save sample data to file for inspection
                filename = f"comprehensive_data_{artist['name'].replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                with open(filename, 'w') as f:
                    json.dump(comprehensive_data, f, indent=2, default=str)
                print(f"   💾 Sample data saved to: {filename}")
                
            else:
                print(f"❌ Failed to collect data for {artist['name']}")
                
        except Exception as e:
            print(f"❌ Error testing {artist['name']}: {e}")
        
        print()  # Add spacing between artists
    
    print("🎯 Comprehensive data collection test completed!")
    print("=" * 60)

def test_musicbrainz_only():
    """Test MusicBrainz integration separately"""
    print("\n🗃️ Testing MusicBrainz Integration Only")
    print("=" * 40)
    
    from musicbrainz_integration import MusicBrainzCollector, MusicBrainzSync
    
    collector = MusicBrainzCollector()
    sync = MusicBrainzSync(collector)
    
    test_names = ["Drake", "Beyoncé", "Ed Sheeran"]
    
    for name in test_names:
        print(f"\n🔍 Testing: {name}")
        try:
            result = sync.sync_artist(name)
            if result:
                print(f"   ✅ Success: {len(result.get('releases', []))} releases, {len(result.get('recordings', []))} recordings")
                print(f"   🏷️  Tags: {', '.join(result.get('tags', [])[:5])}...")
                print(f"   🌍 Genres: {', '.join(result.get('genres', [])[:3])}...")
            else:
                print(f"   ❌ Failed")
        except Exception as e:
            print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    # Test MusicBrainz integration first
    test_musicbrainz_only()
    
    # Test comprehensive collection
    test_comprehensive_collection()
