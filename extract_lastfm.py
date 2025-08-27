#!/usr/bin/env python3
"""
Last.fm Data Extraction Script
Fetches top artists, artist details, and related data from Last.fm
"""

import os
import time
import json
from datetime import datetime
from dotenv import load_dotenv
import pylast

# Load environment variables
load_dotenv()

class LastFMExtractor:
    def __init__(self, api_key=None):
        """Initialize Last.fm extractor with API key"""
        self.api_key = api_key or os.getenv('LASTFM_API_KEY')
        if not self.api_key:
            raise ValueError("Last.fm API key not found. Please set LASTFM_API_KEY in your .env file")
        
        # Initialize Last.fm network
        self.network = pylast.LastFMNetwork(api_key=self.api_key)
        print(f"✅ Last.fm network initialized with API key: {self.api_key[:8]}...")
    
    def get_top_artists(self, limit=100):
        """Fetch top artists from Last.fm"""
        print(f"🎵 Fetching top {limit} artists from Last.fm...")
        
        try:
            # Get top artists chart
            top_artists = self.network.get_top_artists(limit=limit)
            
            artists_data = []
            for i, artist in enumerate(top_artists, 1):
                try:
                    artist_info = {
                        'rank': i,
                        'name': artist.item.name,
                        'playcount': artist.weight,
                        'mbid': artist.item.get_mbid() if hasattr(artist.item, 'get_mbid') else None,
                        'url': artist.item.get_url() if hasattr(artist.item, 'get_url') else None
                    }
                    artists_data.append(artist_info)
                    
                    if i % 10 == 0:
                        print(f"   Processed {i}/{limit} artists...")
                    
                    # Rate limiting - be nice to Last.fm API
                    time.sleep(0.1)
                    
                except Exception as e:
                    print(f"⚠️  Error processing artist {i}: {str(e)[:100]}...")
                    continue
            
            print(f"✅ Successfully fetched {len(artists_data)} top artists")
            return artists_data
            
        except Exception as e:
            print(f"❌ Error fetching top artists: {str(e)}")
            return []
    
    def get_artist_details(self, artist_name):
        """Get detailed information about a specific artist"""
        print(f"🎤 Fetching details for artist: {artist_name}")
        
        try:
            artist = self.network.get_artist(artist_name)
            
            # Get basic info
            artist_info = {
                'name': artist.get_name(),
                'mbid': artist.get_mbid(),
                'url': artist.get_url(),
                'bio': artist.get_bio('summary') if hasattr(artist, 'get_bio') else None,
                'tags': [tag.item.name for tag in artist.get_top_tags(limit=10)] if hasattr(artist, 'get_top_tags') else [],
                'similar_artists': [similar.item.name for similar in artist.get_similar(limit=10)] if hasattr(artist, 'get_similar') else []
            }
            
            # Get top tracks
            try:
                top_tracks = artist.get_top_tracks(limit=10)
                artist_info['top_tracks'] = [
                    {
                        'name': track.item.title,
                        'playcount': track.weight,
                        'mbid': track.item.get_mbid() if hasattr(track.item, 'get_mbid') else None
                    }
                    for track in top_tracks
                ]
            except Exception as e:
                print(f"⚠️  Could not fetch top tracks: {str(e)[:100]}...")
                artist_info['top_tracks'] = []
            
            # Get top albums
            try:
                top_albums = artist.get_top_albums(limit=10)
                artist_info['top_albums'] = [
                    {
                        'name': album.item.title,
                        'playcount': album.weight,
                        'mbid': album.item.get_mbid() if hasattr(album.item, 'get_mbid') else None
                    }
                    for album in top_albums
                ]
            except Exception as e:
                print(f"⚠️  Could not fetch top albums: {str(e)[:100]}...")
                artist_info['top_albums'] = []
            
            print(f"✅ Successfully fetched details for {artist_name}")
            return artist_info
            
        except Exception as e:
            print(f"❌ Error fetching artist details for {artist_name}: {str(e)}")
            return None
    
    def get_artist_chart_data(self, artist_name, period='7day'):
        """Get chart data for an artist over different time periods"""
        print(f"📊 Fetching chart data for {artist_name} ({period})")
        
        try:
            artist = self.network.get_artist(artist_name)
            
            # Get weekly track chart
            weekly_tracks = artist.get_weekly_track_charts(period)
            
            chart_data = {
                'artist': artist_name,
                'period': period,
                'tracks': [
                    {
                        'name': track.item.title,
                        'playcount': track.weight,
                        'rank': track.rank,
                        'mbid': track.item.get_mbid() if hasattr(track.item, 'get_mbid') else None
                    }
                    for track in weekly_tracks
                ]
            }
            
            print(f"✅ Successfully fetched chart data for {artist_name}")
            return chart_data
            
        except Exception as e:
            print(f"❌ Error fetching chart data for {artist_name}: {str(e)}")
            return None
    
    def get_global_charts(self, limit=50):
        """Get global charts data"""
        print(f"🌍 Fetching global charts (top {limit} tracks)")
        
        try:
            # Get top tracks globally
            top_tracks = self.network.get_top_tracks(limit=limit)
            
            global_charts = {
                'timestamp': datetime.now().isoformat(),
                'tracks': [
                    {
                        'rank': i,
                        'name': track.item.title,
                        'artist': track.item.artist.name,
                        'playcount': track.weight,
                        'mbid': track.item.get_mbid() if hasattr(track.item, 'get_mbid') else None
                    }
                    for i, track in enumerate(top_tracks, 1)
                ]
            }
            
            print(f"✅ Successfully fetched global charts with {len(global_charts['tracks'])} tracks")
            return global_charts
            
        except Exception as e:
            print(f"❌ Error fetching global charts: {str(e)}")
            return None
    
    def save_data_to_file(self, data, filename):
        """Save extracted data to a JSON file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False, default=str)
            print(f"💾 Data saved to {filename}")
        except Exception as e:
            print(f"❌ Error saving data to {filename}: {str(e)}")

def main():
    """Main function to demonstrate Last.fm extraction"""
    print("🎵 Last.fm Data Extraction Script")
    print("=" * 50)
    
    try:
        # Initialize extractor
        extractor = LastFMExtractor()
        
        # 1. Get top artists
        print("\n1️⃣ Fetching top artists...")
        top_artists = extractor.get_top_artists(limit=50)  # Start with 50 for testing
        if top_artists:
            extractor.save_data_to_file(top_artists, 'lastfm_top_artists.json')
        
        # 2. Get details for first few artists
        if top_artists:
            print("\n2️⃣ Fetching detailed artist information...")
            detailed_artists = []
            
            for i, artist in enumerate(top_artists[:5]):  # Get details for first 5 artists
                print(f"\n   Processing artist {i+1}/5: {artist['name']}")
                details = extractor.get_artist_details(artist['name'])
                if details:
                    detailed_artists.append(details)
                
                # Rate limiting between requests
                time.sleep(1)
            
            if detailed_artists:
                extractor.save_data_to_file(detailed_artists, 'lastfm_detailed_artists.json')
        
        # 3. Get global charts
        print("\n3️⃣ Fetching global charts...")
        global_charts = extractor.get_global_charts(limit=25)
        if global_charts:
            extractor.save_data_to_file(global_charts, 'lastfm_global_charts.json')
        
        print("\n🎉 Last.fm extraction completed successfully!")
        print("📁 Check the generated JSON files for extracted data")
        
    except Exception as e:
        print(f"❌ Error in main execution: {str(e)}")
        print("\n💡 Make sure you have set LASTFM_API_KEY in your .env file")

if __name__ == "__main__":
    main()
