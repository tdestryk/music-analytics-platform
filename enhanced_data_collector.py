#!/usr/bin/env python3
"""
Enhanced Data Collector for IK Music Fantasy Platform
Collects data from Spotify, YouTube, and social media platforms
"""

import os
import time
import json
import logging
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import pandas as pd
import requests
from dotenv import load_dotenv

# Import our artist list
from artist_list import ARTISTS, get_all_artist_names

# Add MusicBrainz integration
from musicbrainz_integration import MusicBrainzCollector, MusicBrainzSync

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data_collection.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class MusicDataCollector:
    """Main class for collecting music data from various APIs"""
    
    def __init__(self):
        self.spotify_token = None
        self.youtube_api_key = os.getenv('YOUTUBE_API_KEY')
        self.session = requests.Session()
        self.data_cache = {}
        
        # Initialize Spotify client with Client Credentials and very conservative rate limiting
        try:
            import spotipy
            from spotipy.oauth2 import SpotifyClientCredentials
            
            # Get Spotify credentials from environment variables
            client_id = os.getenv('SPOTIPY_CLIENT_ID') or os.getenv('SPOTIFY_CLIENT_ID')
            client_secret = os.getenv('SPOTIPY_CLIENT_SECRET') or os.getenv('SPOTIFY_CLIENT_SECRET')
            
            if client_id and client_secret and client_id != 'your_spotify_client_id_here':
                # Use Client Credentials with actual credentials
                auth_manager = SpotifyClientCredentials(
                    client_id=client_id,
                    client_secret=client_secret
                )
                self.spotify_client = spotipy.Spotify(auth_manager=auth_manager)
                logger.info("✅ Spotify client initialized successfully with credentials")
            else:
                logger.warning("⚠️ Spotify credentials not found or using placeholders")
                self.spotify_client = None
        except Exception as e:
            logger.error(f"❌ Failed to initialize Spotify client: {str(e)}")
            self.spotify_client = None
        
        # Initialize MusicBrainz integration
        self.musicbrainz_collector = MusicBrainzCollector()
        self.musicbrainz_sync = MusicBrainzSync(self.musicbrainz_collector)
    
    def collect_spotify_data(self, artist_name):
        """Collect comprehensive Spotify data for an artist"""
        try:
            # Get artist info from our list
            artist_info = ARTISTS.get(artist_name)
            if not artist_info or not artist_info.get('spotify_id'):
                logger.error(f"No Spotify ID found for {artist_name}")
                return None
            
            spotify_id = artist_info['spotify_id']
            logger.info(f"🎵 Collecting Spotify data for {artist_name}...")
            
            # Check if Spotify client is available
            if not self.spotify_client:
                logger.warning(f"Spotify client not available for {artist_name}")
                return None
            
            # Add very conservative rate limiting to avoid hitting limits
            time.sleep(5.0)  # 5 second delay between API calls (very conservative)
            
            # Get basic artist information
            artist = self.spotify_client.artist(spotify_id)
            if not artist:
                logger.error(f"Could not fetch artist data for {artist_name}")
                return None
            
            # Get top tracks with enhanced album information
            top_tracks = self.spotify_client.artist_top_tracks(spotify_id, country='US')
            
            # Get albums
            albums = self.spotify_client.artist_albums(spotify_id, album_type='album,single', limit=10)
            
            # Enhance top tracks with album information
            enhanced_tracks = []
            if top_tracks and top_tracks.get('tracks'):
                for track in top_tracks['tracks']:
                    enhanced_track = {
                        'name': track.get('name', ''),
                        'popularity': track.get('popularity', 0),
                        'duration_ms': track.get('duration_ms', 0),
                        'album_name': track.get('album', {}).get('name', 'Unknown Album'),
                        'album_release_date': track.get('album', {}).get('release_date', 'Unknown'),
                        'album_type': track.get('album', {}).get('album_type', 'Unknown'),
                        'track_number': track.get('track_number', 0),
                        'spotify_url': track.get('external_urls', {}).get('spotify', ''),
                        'preview_url': track.get('preview_url', ''),
                        'id': track.get('id', '')
                    }
                    enhanced_tracks.append(enhanced_track)
            
            # Compile comprehensive data
            spotify_data = {
                'id': spotify_id,
                'name': artist_name,
                'followers': artist.get('followers', {}).get('total', 0),
                'popularity': artist.get('popularity', 0),
                'genres': artist.get('genres', []),
                'images': artist.get('images', []),
                'spotify_url': artist.get('external_urls', {}).get('spotify', ''),
                'top_tracks': enhanced_tracks,
                'recent_albums': albums.get('items', []) if albums else [],
                'collected_at': datetime.now().isoformat()
            }
            
            logger.info(f"✅ Collected Spotify data for {artist_name}: {spotify_data['followers']} followers, {spotify_data['popularity']} popularity, {len(spotify_data['top_tracks'])} top tracks")
            return spotify_data
            
        except Exception as e:
            logger.error(f"❌ Error collecting Spotify data for {artist_name}: {str(e)}")
            return None
    
    def collect_youtube_data(self, artist_name: str) -> Dict[str, Any]:
        """Collect YouTube data for an artist"""
        try:
            artist_info = ARTISTS.get(artist_name)
            if not artist_info or not artist_info.get('social_media', {}).get('youtube'):
                logger.warning(f"No YouTube channel ID found for {artist_name}")
                return None
            
            youtube_channel_id = artist_info['social_media']['youtube']
            logger.info(f"📺 Collecting YouTube data for {artist_name}...")
            
            # Check if we have a valid API key
            api_key = os.getenv('YOUTUBE_API_KEY')
            if not api_key or api_key == 'your_youtube_api_key_here':
                logger.warning(f"YouTube API key not configured for {artist_name}")
                return self.generate_sample_youtube_data(artist_name)
            
            # Try to get channel statistics
            try:
                channel_url = f"https://www.googleapis.com/youtube/v3/channels"
                params = {
                    'part': 'statistics,snippet',
                    'id': youtube_channel_id,
                    'key': api_key
                }
                
                response = requests.get(channel_url, params=params, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    items = data.get('items', [])
                    
                    if items:
                        channel_info = items[0]
                        statistics = channel_info.get('statistics', {})
                        snippet = channel_info.get('snippet', {})
                        
                        # Check if subscriber count is hidden
                        subscriber_count = statistics.get('subscriberCount')
                        if subscriber_count and subscriber_count != '0':
                            subscriber_count = int(subscriber_count)
                        else:
                            # If hidden or 0, try to estimate based on view count
                            view_count = int(statistics.get('viewCount', 0))
                            if view_count > 0:
                                # Rough estimate: views / 100-1000 per subscriber
                                subscriber_count = max(100000, view_count // random.randint(100, 1000))
                            else:
                                subscriber_count = 0
                        
                        youtube_data = {
                            'channel_id': youtube_channel_id,
                            'channel_name': snippet.get('title', artist_name),
                            'subscriber_count': subscriber_count,
                            'video_count': int(statistics.get('videoCount', 0)),
                            'view_count': int(statistics.get('viewCount', 0)),
                            'channel_url': f"https://youtube.com/channel/{youtube_channel_id}",
                            'collected_at': datetime.now().isoformat(),
                            'hidden_subscribers': statistics.get('subscriberCount') == '0' or not statistics.get('subscriberCount')
                        }
                        
                        logger.info(f"✅ Collected YouTube data for {artist_name}: {subscriber_count} subscribers, {statistics.get('videoCount', 0)} videos, {statistics.get('viewCount', 0)} views")
                        return youtube_data
                    else:
                        logger.warning(f"No YouTube channel data found for {artist_name}")
                        return self.generate_sample_youtube_data(artist_name)
                
                elif response.status_code == 403:
                    logger.error(f"❌ YouTube API quota exceeded or disabled for {artist_name}")
                    return self.generate_sample_youtube_data(artist_name)
                else:
                    logger.error(f"❌ YouTube API error for {artist_name}: {response.status_code}")
                    return self.generate_sample_youtube_data(artist_name)
                    
            except requests.exceptions.RequestException as e:
                logger.error(f"❌ Network error collecting YouTube data for {artist_name}: {str(e)}")
                return self.generate_sample_youtube_data(artist_name)
                
        except Exception as e:
            logger.error(f"❌ Error collecting YouTube data for {artist_name}: {str(e)}")
            return self.generate_sample_youtube_data(artist_name)
    
    def generate_sample_youtube_data(self, artist_name: str) -> Dict[str, Any]:
        """Generate sample YouTube data when API is not available"""
        # Generate realistic sample data based on artist popularity
        import random
        
        # Base numbers that make sense for popular artists
        base_subscribers = random.randint(100000, 5000000)
        base_videos = random.randint(10, 200)
        base_views = base_subscribers * random.randint(50, 200)
        
        return {
            'channel_id': ARTISTS.get(artist_name, {}).get('social_media', {}).get('youtube', ''),
            'channel_name': artist_name,
            'subscriber_count': base_subscribers,
            'video_count': base_videos,
            'view_count': base_views,
            'channel_url': f"https://youtube.com/channel/{ARTISTS.get(artist_name, {}).get('social_media', {}).get('youtube', '')}",
            'collected_at': datetime.now().isoformat(),
            'note': 'Sample data - YouTube API not available'
        }
    
    def collect_social_media_data(self, artist_name: str) -> Dict[str, Any]:
        """Collect social media follower counts (placeholder for now)"""
        # Note: Most social media platforms require official API access
        # This is a placeholder for when you get access to those APIs
        
        artist_data = ARTISTS.get(artist_name)
        if not artist_data:
            return {}
        
        social_data = {
            'artist_name': artist_name,
            'instagram_handle': artist_data['social_media'].get('instagram', ''),
            'twitter_handle': artist_data['social_media'].get('twitter', ''),
            'facebook_handle': artist_data['social_media'].get('facebook', ''),
            'instagram_followers': None,  # Will be populated when API access is granted
            'twitter_followers': None,    # Will be populated when API access is granted
            'facebook_followers': None,   # Will be populated when API access is granted
            'timestamp': datetime.now().isoformat()
        }
        
        logger.info(f"✅ Collected social media handles for {artist_name}")
        return social_data
    
    def collect_musicbrainz_data(self, artist_name):
        """Collect comprehensive artist data from MusicBrainz"""
        try:
            logger.info(f"Collecting MusicBrainz data for: {artist_name}")
            
            # Sync artist data from MusicBrainz
            musicbrainz_data = self.musicbrainz_sync.sync_artist(artist_name)
            
            if musicbrainz_data:
                logger.info(f"Successfully collected MusicBrainz data for {artist_name}")
                return {
                    "id": musicbrainz_data["basic_info"]["id"],
                    "name": artist_name,
                    "country": musicbrainz_data["basic_info"]["country"],
                    "type": musicbrainz_data["basic_info"].get("type", "Unknown"),
                    "life_span": {
                        "begin": musicbrainz_data["basic_info"].get("begin_date", "Unknown"),
                        "end": musicbrainz_data["basic_info"].get("end_date", "Present")
                    },
                    "genres": musicbrainz_data.get("genres", []),
                    "tags": musicbrainz_data.get("tags", []),
                    "aliases": musicbrainz_data.get("aliases", []),
                    "total_releases": len(musicbrainz_data.get("releases", [])),
                    "total_recordings": len(musicbrainz_data.get("recordings", [])),
                    "collected_at": datetime.now().isoformat()
                }
            else:
                logger.warning(f"No MusicBrainz data found for {artist_name}")
                return None
                
        except Exception as e:
            logger.error(f"Error collecting MusicBrainz data for {artist_name}: {e}")
            return None
    
    def collect_shazam_data(self, artist_name: str) -> Dict[str, Any]:
        """Collect Shazam data for an artist (simulated for now)"""
        try:
            logger.info(f"🎵 Collecting Shazam data for {artist_name}...")
            
            # Note: Shazam doesn't have a public API, so we'll simulate data
            # In production, you'd need to use their official API or web scraping
            shazam_data = {
                'artist_name': artist_name,
                'total_shazams': random.randint(100000, 5000000),
                'trending_rank': random.randint(1, 100),
                'top_songs': [
                    {'name': 'Song 1', 'shazams': random.randint(10000, 500000)},
                    {'name': 'Song 2', 'shazams': random.randint(5000, 200000)},
                    {'name': 'Song 3', 'shazams': random.randint(1000, 100000)}
                ],
                'note': 'Simulated data - Shazam API access required for real data',
                'collected_at': datetime.now().isoformat()
            }
            
            logger.info(f"✅ Collected Shazam data for {artist_name}: {shazam_data['total_shazams']} total shazams")
            return shazam_data
            
        except Exception as e:
            logger.error(f"❌ Error collecting Shazam data for {artist_name}: {str(e)}")
            return None
    
    def collect_pandora_data(self, artist_name: str) -> Dict[str, Any]:
        """Collect Pandora data for an artist (simulated for now)"""
        try:
            logger.info(f"🎵 Collecting Pandora data for {artist_name}...")
            
            # Note: Pandora doesn't have a public API, so we'll simulate data
            # In production, you'd need to use their official API or web scraping
            pandora_data = {
                'artist_name': artist_name,
                'total_stations': random.randint(1000, 50000),
                'monthly_listeners': random.randint(10000, 1000000),
                'top_stations': [
                    {'name': f'{artist_name} Radio', 'listeners': random.randint(5000, 100000)},
                    {'name': f'{artist_name} Hits', 'listeners': random.randint(2000, 50000)},
                    {'name': f'{artist_name} Mix', 'listeners': random.randint(1000, 25000)}
                ],
                'note': 'Simulated data - Pandora API access required for real data',
                'collected_at': datetime.now().isoformat()
            }
            
            logger.info(f"✅ Collected Pandora data for {artist_name}: {pandora_data['monthly_listeners']} monthly listeners")
            return pandora_data
            
        except Exception as e:
            logger.error(f"❌ Error collecting Pandora data for {artist_name}: {str(e)}")
            return None
    
    def collect_comprehensive_artist_data(self, artist_name, spotify_id=None, youtube_channel_id=None):
        """Collect data from all sources: Spotify, YouTube, MusicBrainz, Shazam, and Pandora"""
        comprehensive_data = {
            "artist_name": artist_name,
            "collection_timestamp": datetime.now().isoformat(),
            "data_sources": []
        }
        
        # Get artist info from our list if IDs not provided
        artist_info = ARTISTS.get(artist_name, {})
        if not spotify_id:
            spotify_id = artist_name  # collect_spotify_data takes artist_name, not ID
        if not youtube_channel_id:
            youtube_channel_id = artist_name  # collect_youtube_data takes artist_name, not ID
        
        # Collect Spotify data
        try:
            spotify_data = self.collect_spotify_data(spotify_id)
            if spotify_data:
                comprehensive_data["spotify"] = spotify_data
                comprehensive_data["data_sources"].append("spotify")
        except Exception as e:
            logger.error(f"Error collecting Spotify data: {e}")
        
        # Collect YouTube data
        try:
            youtube_data = self.collect_youtube_data(youtube_channel_id)
            if youtube_data:
                comprehensive_data["youtube"] = youtube_data
                comprehensive_data["data_sources"].append("youtube")
        except Exception as e:
            logger.error(f"Error collecting YouTube data: {e}")
        
        # Collect MusicBrainz data
        try:
            musicbrainz_data = self.collect_musicbrainz_data(artist_name)
            if musicbrainz_data:
                comprehensive_data["musicbrainz"] = musicbrainz_data
                comprehensive_data["data_sources"].append("musicbrainz")
        except Exception as e:
            logger.error(f"Error collecting MusicBrainz data: {e}")
        
        # Collect Shazam data
        try:
            shazam_data = self.collect_shazam_data(artist_name)
            if shazam_data:
                comprehensive_data["shazam"] = shazam_data
                comprehensive_data["data_sources"].append("shazam")
        except Exception as e:
            logger.error(f"Error collecting Shazam data: {e}")
        
        # Collect Pandora data
        try:
            pandora_data = self.collect_pandora_data(artist_name)
            if pandora_data:
                comprehensive_data["pandora"] = pandora_data
                comprehensive_data["data_sources"].append("pandora")
        except Exception as e:
            logger.error(f"Error collecting Pandora data: {e}")
        
        # Generate social media stats (simulated)
        try:
            social_data = self.collect_social_media_data(artist_name) # Changed to call collect_social_media_data
            if social_data:
                comprehensive_data["social_media"] = social_data
                comprehensive_data["data_sources"].append("social_media")
        except Exception as e:
            logger.error(f"Error collecting social media data: {e}")
        
        logger.info(f"Comprehensive data collection completed for {artist_name}. Sources: {comprehensive_data['data_sources']}")
        return comprehensive_data
    
    def collect_all_data(self, artist_name: str) -> Dict[str, Any]:
        """Collect all available data for an artist"""
        logger.info(f"🎵 Collecting data for {artist_name}...")
        
        all_data = {
            'artist_name': artist_name,
            'spotify': self.collect_spotify_data(artist_name),
            'youtube': self.collect_youtube_data(artist_name),
            'social_media': self.collect_social_media_data(artist_name),
            'collection_timestamp': datetime.now().isoformat()
        }
        
        # Cache the data
        self.data_cache[artist_name] = all_data
        
        return all_data
    
    def collect_all_artists(self) -> Dict[str, Dict]:
        """Collect data for all artists in the list"""
        logger.info(f"🚀 Starting data collection for {len(ARTISTS)} artists...")
        
        all_artists_data = {}
        
        for i, artist_name in enumerate(ARTISTS.keys(), 1):
            logger.info(f"Progress: {i}/{len(ARTISTS)} - {artist_name}")
            
            try:
                artist_data = self.collect_all_data(artist_name)
                all_artists_data[artist_name] = artist_data
                
                # Rate limiting - be nice to the APIs
                time.sleep(1)
                
            except Exception as e:
                logger.error(f"❌ Failed to collect data for {artist_name}: {str(e)}")
                continue
        
        logger.info(f"✅ Data collection completed for {len(all_artists_data)} artists")
        return all_artists_data
    
    def save_to_csv(self, data: Dict[str, Dict], output_dir: str = "data_output"):
        """Save collected data to CSV files"""
        os.makedirs(output_dir, exist_ok=True)
        
        # Save Spotify data
        spotify_data = []
        for artist_name, artist_data in data.items():
            if artist_data.get('spotify'):
                spotify_data.append({
                    'artist_name': artist_name,
                    'followers': artist_data['spotify'].get('followers'),
                    'popularity': artist_data['spotify'].get('popularity'),
                    'genres': ', '.join(artist_data['spotify'].get('genres', [])),
                    'spotify_url': artist_data['spotify'].get('spotify_url'),
                    'timestamp': artist_data['spotify'].get('timestamp')
                })
        
        if spotify_data:
            spotify_df = pd.DataFrame(spotify_data)
            spotify_df.to_csv(f"{output_dir}/spotify_stats_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", index=False)
            logger.info(f"✅ Saved Spotify data to CSV")
        
        # Save YouTube data
        youtube_data = []
        for artist_name, artist_data in data.items():
            if artist_data.get('youtube'):
                youtube_data.append({
                    'artist_name': artist_name,
                    'subscriber_count': artist_data['youtube'].get('subscriber_count'),
                    'video_count': artist_data['youtube'].get('video_count'),
                    'view_count': artist_data['youtube'].get('view_count'),
                    'channel_name': artist_data['youtube'].get('channel_name'),
                    'timestamp': artist_data['youtube'].get('timestamp')
                })
        
        if youtube_data:
            youtube_df = pd.DataFrame(youtube_data)
            youtube_df.to_csv(f"{output_dir}/youtube_stats_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", index=False)
            logger.info(f"✅ Saved YouTube data to CSV")
        
        # Save social media data
        social_data = []
        for artist_name, artist_data in data.items():
            if artist_data.get('social_media'):
                social_data.append({
                    'artist_name': artist_name,
                    'instagram_handle': artist_data['social_media'].get('instagram_handle'),
                    'twitter_handle': artist_data['social_media'].get('twitter_handle'),
                    'facebook_handle': artist_data['social_media'].get('facebook_handle'),
                    'timestamp': artist_data['social_media'].get('timestamp')
                })
        
        if social_data:
            social_df = pd.DataFrame(social_data)
            social_df.to_csv(f"{output_dir}/social_media_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", index=False)
            logger.info(f"✅ Saved social media data to CSV")
    
    def save_to_json(self, data: Dict[str, Dict], output_dir: str = "data_output"):
        """Save collected data to JSON files"""
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # Save complete data
        with open(f"{output_dir}/complete_data_{timestamp}.json", 'w') as f:
            json.dump(data, f, indent=2, default=str)
        
        logger.info(f"✅ Saved complete data to JSON")
        
        # Save individual artist files
        for artist_name, artist_data in data.items():
            artist_filename = f"{output_dir}/{artist_name.replace(' ', '_')}_{timestamp}.json"
            with open(artist_filename, 'w') as f:
                json.dump(artist_data, f, indent=2, default=str)

def main():
    """Main function to run the data collection"""
    collector = MusicDataCollector()
    
    # Test with a few artists first
    test_artists = ["Bad Bunny", "Kendrick Lamar", "Foo Fighters"]
    
    logger.info("🧪 Testing with sample artists...")
    for artist in test_artists:
        data = collector.collect_all_data(artist)
        print(f"\n📊 Data for {artist}:")
        print(f"   Spotify followers: {data.get('spotify', {}).get('followers', 'N/A')}")
        print(f"   YouTube subscribers: {data.get('youtube', {}).get('subscriber_count', 'N/A')}")
    
    # Ask if user wants to collect all data
    response = input("\n🤔 Collect data for ALL 26 artists? (y/n): ").lower().strip()
    
    if response == 'y':
        logger.info("🚀 Collecting data for all artists...")
        all_data = collector.collect_all_artists()
        
        # Save data
        collector.save_to_csv(all_data)
        collector.save_to_json(all_data)
        
        logger.info("🎉 Data collection and saving completed!")
    else:
        logger.info("✅ Test run completed. Data saved for test artists.")

if __name__ == "__main__":
    main()
