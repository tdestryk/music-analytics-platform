#!/usr/bin/env python3
"""
Test script to verify Spotify integration is working
"""

import os
from dotenv import load_dotenv
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials

# Load environment variables
load_dotenv()

def test_spotify_connection():
    """Test Spotify API connection"""
    print("🎵 Testing Spotify connection...")
    
    try:
        # Try both variable names
        client_id = os.getenv('SPOTIPY_CLIENT_ID') or os.getenv('SPOTIFY_CLIENT_ID')
        client_secret = os.getenv('SPOTIPY_CLIENT_SECRET') or os.getenv('SPOTIFY_CLIENT_SECRET')
        
        print(f"Client ID found: {'Yes' if client_id else 'No'}")
        print(f"Client Secret found: {'Yes' if client_secret else 'No'}")
        
        if not client_id or not client_secret:
            print("❌ Spotify credentials not found")
            return False
        
        if client_id == 'your_spotify_client_id_here':
            print("❌ Please update .env file with actual Spotify credentials")
            return False
        
        # Test connection
        auth_manager = SpotifyClientCredentials(
            client_id=client_id,
            client_secret=client_secret
        )
        sp = spotipy.Spotify(auth_manager=auth_manager)
        
        # Try to get a simple artist (Taylor Swift)
        artist = sp.artist('06HL4z0CvFAxyc27GXpf02')
        if artist:
            print(f"✅ Spotify connection successful!")
            print(f"   Test artist: {artist['name']}")
            print(f"   Followers: {artist['followers']['total']:,}")
            print(f"   Popularity: {artist['popularity']}")
            print(f"   Genres: {', '.join(artist['genres'][:3])}")
            return True
        else:
            print("❌ Spotify connection failed")
            return False
            
    except Exception as e:
        print(f"❌ Spotify connection error: {str(e)}")
        return False

def test_artist_search():
    """Test searching for an artist"""
    print("\n🔍 Testing artist search...")
    
    try:
        client_id = os.getenv('SPOTIPY_CLIENT_ID') or os.getenv('SPOTIFY_CLIENT_ID')
        client_secret = os.getenv('SPOTIPY_CLIENT_SECRET') or os.getenv('SPOTIFY_CLIENT_SECRET')
        
        if not client_id or not client_secret:
            print("❌ No credentials available")
            return False
        
        auth_manager = SpotifyClientCredentials(
            client_id=client_id,
            client_secret=client_secret
        )
        sp = spotipy.Spotify(auth_manager=auth_manager)
        
        # Search for Taylor Swift
        results = sp.search(q='Taylor Swift', type='artist', limit=1)
        if results['artists']['items']:
            artist = results['artists']['items'][0]
            print(f"✅ Found artist: {artist['name']}")
            print(f"   Spotify ID: {artist['id']}")
            print(f"   Followers: {artist['followers']['total']:,}")
            return True
        else:
            print("❌ No artists found")
            return False
            
    except Exception as e:
        print(f"❌ Search error: {str(e)}")
        return False

if __name__ == "__main__":
    print("🎵 Spotify Integration Test")
    print("=" * 40)
    
    # Test basic connection
    connection_ok = test_spotify_connection()
    
    if connection_ok:
        # Test artist search
        test_artist_search()
    
    print("\n" + "=" * 40)
    if connection_ok:
        print("✅ Spotify integration is working!")
    else:
        print("❌ Spotify integration needs fixing")
