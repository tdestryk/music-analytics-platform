#!/usr/bin/env python3
"""
YouTube Channel Verification Script
Tests all YouTube channel IDs in your artist list to ensure they're working
"""

import os
import requests
from dotenv import load_dotenv
from artist_list import ARTISTS

# Load environment variables
load_dotenv()

def test_youtube_channel(channel_id, artist_name):
    """Test if a YouTube channel ID is valid and working"""
    try:
        # Test with YouTube Data API
        api_key = os.getenv('YOUTUBE_API_KEY')
        if not api_key:
            return False, "No API key configured"
        
        url = "https://www.googleapis.com/youtube/v3/channels"
        params = {
            'part': 'statistics,snippet',
            'id': channel_id,
            'key': api_key
        }
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            items = data.get('items', [])
            
            if items:
                channel_info = items[0]
                snippet = channel_info.get('snippet', {})
                statistics = channel_info.get('statistics', {})
                
                # Extract key information
                channel_name = snippet.get('title', 'Unknown')
                subscriber_count = statistics.get('subscriberCount', '0')
                video_count = statistics.get('videoCount', '0')
                view_count = statistics.get('viewCount', '0')
                
                return True, {
                    'name': channel_name,
                    'subscribers': subscriber_count,
                    'videos': video_count,
                    'views': view_count
                }
            else:
                return False, "Channel not found"
        else:
            return False, f"API Error: {response.status_code}"
            
    except Exception as e:
        return False, f"Error: {str(e)}"

def verify_all_channels():
    """Verify all YouTube channels in the artist list"""
    print("🎵 YouTube Channel Verification")
    print("=" * 50)
    
    working_channels = []
    broken_channels = []
    
    for artist_name, artist_info in ARTISTS.items():
        youtube_id = artist_info.get('social_media', {}).get('youtube')
        
        if not youtube_id:
            print(f"❌ {artist_name}: No YouTube ID configured")
            continue
        
        print(f"\n🔍 Testing {artist_name}...")
        print(f"   Channel ID: {youtube_id}")
        
        success, result = test_youtube_channel(youtube_id, artist_name)
        
        if success:
            data = result
            print(f"   ✅ Working: {data['name']}")
            print(f"   📊 Subscribers: {int(data['subscribers']):,}")
            print(f"   🎬 Videos: {data['videos']}")
            print(f"   👀 Views: {int(data['views']):,}")
            working_channels.append(artist_name)
        else:
            print(f"   ❌ Broken: {result}")
            broken_channels.append((artist_name, youtube_id, result))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 VERIFICATION SUMMARY")
    print("=" * 50)
    print(f"✅ Working channels: {len(working_channels)}")
    print(f"❌ Broken channels: {len(broken_channels)}")
    
    if broken_channels:
        print("\n🚨 BROKEN CHANNELS TO FIX:")
        for artist, channel_id, error in broken_channels:
            print(f"   {artist}: {channel_id} - {error}")
    
    if working_channels:
        print(f"\n✅ WORKING CHANNELS:")
        for artist in working_channels[:10]:  # Show first 10
            print(f"   {artist}")
        if len(working_channels) > 10:
            print(f"   ... and {len(working_channels) - 10} more")
    
    return working_channels, broken_channels

def suggest_fixes(broken_channels):
    """Suggest fixes for broken channels"""
    if not broken_channels:
        return
    
    print("\n🔧 SUGGESTED FIXES:")
    print("=" * 30)
    
    for artist, channel_id, error in broken_channels:
        print(f"\n🎵 {artist}:")
        print(f"   Current ID: {channel_id}")
        print(f"   Error: {error}")
        print(f"   Action: Check YouTube channel manually and update ID")

if __name__ == "__main__":
    working, broken = verify_all_channels()
    
    if broken:
        suggest_fixes(broken)
        print(f"\n⚠️  You have {len(broken)} broken YouTube channels to fix!")
    else:
        print("\n🎉 All YouTube channels are working perfectly!")
    
    print(f"\n📈 Success rate: {len(working)}/{len(working) + len(broken)} ({len(working)/(len(working) + len(broken))*100:.1f}%)")
