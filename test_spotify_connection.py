#!/usr/bin/env python3
"""
Test Spotify API Connection
Simple script to verify Spotify credentials and connection
"""

import os
from dotenv import load_dotenv
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials

def test_spotify_connection():
    """Test Spotify API connection and credentials"""
    print("🎵 Testing Spotify API Connection...")
    
    # Load environment variables
    load_dotenv()
    
    # Get Spotify credentials
    client_id = os.getenv('SPOTIPY_CLIENT_ID')
    client_secret = os.getenv('SPOTIPY_CLIENT_SECRET')
    
    print(f"Client ID: {client_id}")
    print(f"Client Secret: {client_secret}")
    
    # Check if credentials are complete
    if not client_id or not client_secret:
        print("❌ Missing Spotify credentials")
        return False
    
    if len(client_id) < 32 or len(client_secret) < 32:
        print("❌ Spotify credentials appear incomplete")
        print(f"Client ID length: {len(client_id)} (should be 32)")
        print(f"Client Secret length: {len(client_secret)} (should be 32)")
        return False
    
    try:
        # Try to create Spotify client
        print("🔄 Creating Spotify client...")
        sp = spotipy.Spotify(client_credentials_manager=SpotifyClientCredentials(
            client_id=client_id,
            client_secret=client_secret
        ))
        
        # Test API call
        print("🔄 Testing API call...")
        results = sp.search(q='Taylor Swift', type='artist', limit=1)
        
        if results['artists']['items']:
            artist = results['artists']['items'][0]
            print(f"✅ Success! Found artist: {artist['name']}")
            print(f"   Followers: {artist['followers']['total']:,}")
            print(f"   Popularity: {artist['popularity']}")
            print(f"   Genres: {', '.join(artist['genres'])}")
            return True
        else:
            print("❌ No artists found in search")
            return False
            
    except Exception as e:
        print(f"❌ Error connecting to Spotify: {str(e)}")
        return False

def test_artist_data():
    """Test getting specific artist data"""
    print("\n🎭 Testing Artist Data Collection...")
    
    try:
        from enhanced_data_collector import MusicDataCollector
        
        collector = MusicDataCollector()
        
        # Test with Taylor Swift
        print("🔄 Collecting Taylor Swift data...")
        spotify_data = collector.collect_spotify_data('Taylor Swift')
        
        if spotify_data:
            print("✅ Successfully collected Spotify data:")
            print(f"   Followers: {spotify_data.get('followers', 'N/A'):,}")
            print(f"   Popularity: {spotify_data.get('popularity', 'N/A')}")
            print(f"   Genres: {', '.join(spotify_data.get('genres', []))}")
        else:
            print("❌ No Spotify data collected")
            
    except Exception as e:
        print(f"❌ Error in data collection: {str(e)}")

if __name__ == "__main__":
    print("=" * 50)
    print("🎵 SPOTIFY API CONNECTION TEST")
    print("=" * 50)
    
    # Test basic connection
    if test_spotify_connection():
        print("\n✅ Spotify API connection successful!")
        
        # Test data collection
        test_artist_data()
    else:
        print("\n❌ Spotify API connection failed!")
        print("\n🔧 To fix this:")
        print("1. Go to https://developer.spotify.com/dashboard")
        print("2. Log in to your Spotify account")
        print("3. Find your app (or create a new one)")
        print("4. Copy the complete Client ID and Client Secret")
        print("5. Update your .env file")
        print("6. Make sure both keys are exactly 32 characters long")
    
    print("\n" + "=" * 50)
