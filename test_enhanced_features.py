#!/usr/bin/env python3
"""
Test script for enhanced features: Shazam, Pandora, and enhanced Spotify track data
"""

import os
import sys
from dotenv import load_dotenv

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from enhanced_data_collector import MusicDataCollector
from artist_list import ARTISTS

def test_enhanced_features():
    """Test the new Shazam, Pandora, and enhanced Spotify features"""
    
    print("🧪 Testing Enhanced Features...")
    
    # Initialize collector
    collector = MusicDataCollector()
    
    # Test with a known artist
    test_artist = "Garbage"
    print(f"\n🎵 Testing with {test_artist}...")
    
    try:
        # Test comprehensive data collection
        print("📊 Collecting comprehensive data...")
        comprehensive_data = collector.collect_comprehensive_artist_data(test_artist)
        
        if comprehensive_data:
            print(f"✅ Comprehensive data collected successfully!")
            print(f"   Sources: {comprehensive_data.get('data_sources', [])}")
            
            # Check each data source
            if comprehensive_data.get('spotify'):
                spotify = comprehensive_data['spotify']
                print(f"🎵 Spotify: {spotify.get('followers', 0):,} followers, {spotify.get('top_tracks_count', 0)} top tracks")
                
                # Check enhanced track data
                if spotify.get('top_tracks'):
                    print(f"   Top track: {spotify['top_tracks'][0].get('name', 'Unknown')}")
                    print(f"   Track popularity: {spotify['top_tracks'][0].get('popularity', 0)}/100")
            
            if comprehensive_data.get('youtube'):
                youtube = comprehensive_data['youtube']
                print(f"📺 YouTube: {youtube.get('subscriber_count', 0):,} subscribers")
            
            if comprehensive_data.get('shazam'):
                shazam = comprehensive_data['shazam']
                print(f"🎵 Shazam: {shazam.get('total_shazams', 0):,} total shazams")
                print(f"   Trending rank: {shazam.get('trending_rank', 'N/A')}")
            
            if comprehensive_data.get('pandora'):
                pandora = comprehensive_data['pandora']
                print(f"🎵 Pandora: {pandora.get('monthly_listeners', 0):,} monthly listeners")
                print(f"   Total stations: {pandora.get('total_stations', 0):,}")
            
            if comprehensive_data.get('musicbrainz'):
                print(f"🎭 MusicBrainz: Data collected")
            
            if comprehensive_data.get('social_media'):
                print(f"📱 Social Media: Data collected")
        
        else:
            print("❌ Failed to collect comprehensive data")
            
    except Exception as e:
        print(f"❌ Error during testing: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    load_dotenv()
    test_enhanced_features()
