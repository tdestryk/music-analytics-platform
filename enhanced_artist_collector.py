#!/usr/bin/env python3
"""
Enhanced Artist Data Collector
Integrates Spotify, YouTube, and Last.fm for specific 26 artists
"""

import os
import time
import json
from datetime import datetime
from dotenv import load_dotenv
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import requests
from extract_lastfm import LastFMExtractor
from supabase_direct import SupabaseDirectConnection

# Load environment variables
load_dotenv()

class EnhancedArtistCollector:
    def __init__(self):
        """Initialize the enhanced artist collector"""
        # Initialize Spotify
        try:
            self.spotify = spotipy.Spotify(
                client_credentials_manager=SpotifyClientCredentials(
                    client_id=os.getenv('SPOTIPY_CLIENT_ID'),
                    client_secret=os.getenv('SPOTIPY_CLIENT_SECRET')
                )
            )
            print("✅ Spotify client initialized")
        except Exception as e:
            print(f"⚠️  Spotify initialization failed: {str(e)}")
            self.spotify = None
        
        # Initialize Last.fm
        try:
            self.lastfm = LastFMExtractor()
            print("✅ Last.fm client initialized")
        except Exception as e:
            print(f"⚠️  Last.fm initialization failed: {str(e)}")
            self.lastfm = None
        
        # Initialize database
        try:
            self.db = SupabaseDirectConnection()
            self.db.connect()
            print("✅ Database connection established")
        except Exception as e:
            print(f"⚠️  Database connection failed: {str(e)}")
            self.db = None
        
        # YouTube API key
        self.youtube_api_key = os.getenv('YOUTUBE_API_KEY')
        if self.youtube_api_key:
            print("✅ YouTube API key loaded")
        else:
            print("⚠️  YouTube API key not found")
    
    def get_spotify_artist_data(self, artist_name):
        """Get comprehensive Spotify data for an artist"""
        if not self.spotify:
            return None
        
        try:
            # Search for artist
            results = self.spotify.search(q=artist_name, type='artist', limit=1)
            if not results['artists']['items']:
                return None
            
            artist = results['artists']['items'][0]
            
            # Get detailed artist info
            artist_id = artist['id']
            detailed_artist = self.spotify.artist(artist_id)
            
            # Get top tracks
            top_tracks = self.spotify.artist_top_tracks(artist_id, country='US')
            
            # Get albums
            albums = self.spotify.artist_albums(artist_id, album_type='album,single', limit=20)
            
            # Get related artists
            try:
                related = self.spotify.artist_related_artists(artist_id)
                related_artists = [a['name'] for a in related['artists'][:10]]
            except:
                related_artists = []
            
            spotify_data = {
                'spotify_id': artist_id,
                'name': artist['name'],
                'followers': artist['followers']['total'],
                'popularity': artist['popularity'],
                'genres': artist['genres'],
                'image_url': artist['images'][0]['url'] if artist['images'] else None,
                'top_tracks': [
                    {
                        'name': track['name'],
                        'spotify_id': track['id'],
                        'popularity': track['popularity'],
                        'duration_ms': track['duration_ms']
                    }
                    for track in top_tracks['tracks'][:10]
                ],
                'albums': [
                    {
                        'name': album['name'],
                        'spotify_id': album['id'],
                        'release_date': album['release_date'],
                        'album_type': album['album_type']
                    }
                    for album in albums['items'][:10]
                ],
                'related_artists': related_artists
            }
            
            return spotify_data
            
        except Exception as e:
            print(f"⚠️  Error getting Spotify data for {artist_name}: {str(e)[:100]}...")
            return None
    
    def get_youtube_artist_data(self, artist_name):
        """Get YouTube data for an artist"""
        if not self.youtube_api_key:
            return None
        
        try:
            # Search for artist channel
            search_url = "https://www.googleapis.com/youtube/v3/search"
            params = {
                'part': 'snippet',
                'q': f"{artist_name} music",
                'type': 'channel',
                'key': self.youtube_api_key,
                'maxResults': 1
            }
            
            response = requests.get(search_url, params=params)
            if response.status_code != 200:
                print(f"⚠️  YouTube API error: {response.status_code}")
                return None
            
            data = response.json()
            if not data['items']:
                return None
            
            channel_id = data['items'][0]['snippet']['channelId']
            channel_title = data['items'][0]['snippet']['title']
            
            # Get channel statistics
            stats_url = "https://www.googleapis.com/youtube/v3/channels"
            stats_params = {
                'part': 'statistics,snippet',
                'id': channel_id,
                'key': self.youtube_api_key
            }
            
            stats_response = requests.get(stats_url, params=stats_params)
            if stats_response.status_code != 200:
                return None
            
            stats_data = stats_response.json()
            if not stats_data['items']:
                return None
            
            channel_stats = stats_data['items'][0]['statistics']
            
            # Get recent videos
            videos_url = "https://www.googleapis.com/youtube/v3/search"
            videos_params = {
                'part': 'snippet',
                'channelId': channel_id,
                'type': 'video',
                'order': 'date',
                'key': self.youtube_api_key,
                'maxResults': 10
            }
            
            videos_response = requests.get(videos_url, params=videos_params)
            videos_data = videos_response.json() if videos_response.status_code == 200 else {'items': []}
            
            youtube_data = {
                'youtube_channel_id': channel_id,
                'channel_name': channel_title,
                'subscribers': int(channel_stats.get('subscriberCount', 0)),
                'video_count': int(channel_stats.get('videoCount', 0)),
                'view_count': int(channel_stats.get('viewCount', 0)),
                'recent_videos': [
                    {
                        'title': video['snippet']['title'],
                        'video_id': video['id']['videoId'],
                        'published_at': video['snippet']['publishedAt'],
                        'view_count': video['snippet'].get('viewCount', 0)
                    }
                    for video in videos_data['items'][:5]
                ]
            }
            
            return youtube_data
            
        except Exception as e:
            print(f"⚠️  Error getting YouTube data for {artist_name}: {str(e)[:100]}...")
            return None
    
    def get_lastfm_artist_data(self, artist_name):
        """Get Last.fm data for an artist"""
        if not self.lastfm:
            return None
        
        try:
            detailed_data = self.lastfm.get_artist_details(artist_name)
            if detailed_data:
                # Get chart data for the last 7 days
                chart_data = self.lastfm.get_artist_chart_data(artist_name, period='7day')
                
                lastfm_data = {
                    'name': detailed_data['name'],
                    'mbid': detailed_data.get('mbid'),
                    'bio': detailed_data.get('bio'),
                    'tags': detailed_data.get('tags', []),
                    'similar_artists': detailed_data.get('similar_artists', []),
                    'top_tracks': detailed_data.get('top_tracks', []),
                    'top_albums': detailed_data.get('top_albums', []),
                    'chart_data': chart_data
                }
                
                return lastfm_data
            
            return None
            
        except Exception as e:
            print(f"⚠️  Error getting Last.fm data for {artist_name}: {str(e)[:100]}...")
            return None
    
    def save_comprehensive_artist_data(self, artist_name, spotify_data, youtube_data, lastfm_data):
        """Save comprehensive artist data to database"""
        if not self.db:
            return None
        
        try:
            # Check if artist exists
            check_query = "SELECT id FROM artists WHERE name = %s"
            result = self.db.execute_query(check_query, (artist_name,))
            
            if result:
                artist_id = result[0]['id']
                print(f"   📝 Artist {artist_name} already exists (ID: {artist_id})")
            else:
                # Insert new artist
                insert_query = """
                INSERT INTO artists (name, spotify_id, country, genres, image_url, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, NOW(), NOW())
                RETURNING id
                """
                
                genres = spotify_data['genres'] if spotify_data else []
                image_url = spotify_data['image_url'] if spotify_data else None
                
                result = self.db.execute_query(insert_query, (
                    artist_name,
                    spotify_data['spotify_id'] if spotify_data else None,
                    'Unknown',
                    genres,
                    image_url
                ))
                artist_id = result[0]['id']
                print(f"   ✨ New artist {artist_name} created (ID: {artist_id})")
            
            # Save Spotify stats
            if spotify_data:
                spotify_stats = {
                    'followers_count': spotify_data['followers'],
                    'popularity_score': spotify_data['popularity'],
                    'total_plays': None
                }
                self.save_artist_stats(artist_id, 'spotify', spotify_stats)
                
                # Save tracks
                for track in spotify_data['top_tracks']:
                    self.save_track_data(artist_id, track, 'spotify')
                
                # Save albums
                for album in spotify_data['albums']:
                    self.save_album_data(artist_id, album, 'spotify')
            
            # Save YouTube stats
            if youtube_data:
                youtube_stats = {
                    'followers_count': youtube_data['subscribers'],
                    'popularity_score': None,
                    'total_plays': youtube_data['view_count']
                }
                self.save_artist_stats(artist_id, 'youtube', youtube_stats)
            
            # Save Last.fm data
            if lastfm_data:
                self.save_lastfm_artist_data(artist_id, lastfm_data)
                
                lastfm_stats = {
                    'followers_count': None,
                    'popularity_score': None,
                    'total_plays': sum(track.get('playcount', 0) for track in lastfm_data.get('top_tracks', []))
                }
                self.save_artist_stats(artist_id, 'lastfm', lastfm_stats)
            
            return artist_id
            
        except Exception as e:
            print(f"   ❌ Error saving comprehensive data for {artist_name}: {str(e)[:100]}...")
            return None
    
    def save_artist_stats(self, artist_id, platform, stats_data):
        """Save artist statistics"""
        if not self.db:
            return
        
        try:
            stats_query = """
            INSERT INTO artist_stats 
            (artist_id, platform, followers_count, popularity_score, total_plays, collected_at, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, NOW(), NOW(), NOW())
            ON CONFLICT (artist_id, platform, collected_at) 
            DO UPDATE SET 
                followers_count = EXCLUDED.followers_count,
                popularity_score = EXCLUDED.popularity_score,
                total_plays = EXCLUDED.total_plays,
                updated_at = NOW()
            """
            
            self.db.execute_query(stats_query, (
                artist_id,
                platform,
                stats_data.get('followers_count'),
                stats_data.get('popularity_score'),
                stats_data.get('total_plays')
            ))
            
        except Exception as e:
            print(f"   ❌ Error saving {platform} stats: {str(e)[:100]}...")
    
    def save_track_data(self, artist_id, track_data, source):
        """Save track data"""
        if not self.db:
            return
        
        try:
            track_query = """
            INSERT INTO tracks (artist_id, spotify_id, name, popularity, created_at, updated_at)
            VALUES (%s, %s, %s, %s, NOW(), NOW())
            ON CONFLICT (spotify_id) DO UPDATE SET
                name = EXCLUDED.name,
                popularity = EXCLUDED.popularity,
                updated_at = NOW()
            """
            
            self.db.execute_query(track_query, (
                artist_id,
                track_data.get('spotify_id'),
                track_data['name'],
                track_data.get('popularity')
            ))
            
        except Exception as e:
            print(f"   ❌ Error saving track data: {str(e)[:100]}...")
    
    def save_album_data(self, artist_id, album_data, source):
        """Save album data"""
        if not self.db:
            return
        
        try:
            album_query = """
            INSERT INTO albums (artist_id, spotify_id, name, release_date, created_at, updated_at)
            VALUES (%s, %s, %s, %s, NOW(), NOW())
            ON CONFLICT (spotify_id) DO UPDATE SET
                name = EXCLUDED.name,
                release_date = EXCLUDED.release_date,
                updated_at = NOW()
            """
            
            self.db.execute_query(album_query, (
                artist_id,
                album_data.get('spotify_id'),
                album_data['name'],
                album_data.get('release_date')
            ))
            
        except Exception as e:
            print(f"   ❌ Error saving album data: {str(e)[:100]}...")
    
    def save_lastfm_artist_data(self, artist_id, lastfm_data):
        """Save Last.fm specific data"""
        if not self.db:
            return
        
        try:
            # Save artist metadata
            artist_metadata_query = """
            INSERT INTO lastfm_artist_data 
            (artist_id, lastfm_name, lastfm_mbid, bio_summary, tags, similar_artists, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, NOW(), NOW())
            ON CONFLICT (artist_id, lastfm_name) 
            DO UPDATE SET 
                lastfm_mbid = EXCLUDED.lastfm_mbid,
                bio_summary = EXCLUDED.bio_summary,
                tags = EXCLUDED.tags,
                similar_artists = EXCLUDED.similar_artists,
                updated_at = NOW()
            """
            
            self.db.execute_query(artist_metadata_query, (
                artist_id,
                lastfm_data['name'],
                lastfm_data.get('mbid'),
                lastfm_data.get('bio'),
                lastfm_data.get('tags', []),
                lastfm_data.get('similar_artists', [])
            ))
            
        except Exception as e:
            print(f"   ❌ Error saving Last.fm data: {str(e)[:100]}...")
    
    def collect_data_for_artist_list(self, artist_list):
        """Collect comprehensive data for a list of artists"""
        print(f"🚀 Starting comprehensive data collection for {len(artist_list)} artists")
        print("=" * 70)
        
        successful_collections = 0
        
        for i, artist_name in enumerate(artist_list, 1):
            print(f"\n[{i}/{len(artist_list)}] 🎵 Processing: {artist_name}")
            
            try:
                # Collect data from all sources
                spotify_data = self.get_spotify_artist_data(artist_name)
                youtube_data = self.get_youtube_artist_data(artist_name)
                lastfm_data = self.get_lastfm_artist_data(artist_name)
                
                # Save comprehensive data
                artist_id = self.save_comprehensive_artist_data(
                    artist_name, spotify_data, youtube_data, lastfm_data
                )
                
                if artist_id:
                    successful_collections += 1
                    print(f"   ✅ {artist_name} data collected and saved")
                else:
                    print(f"   ❌ {artist_name} data collection failed")
                
                # Rate limiting between artists
                time.sleep(1)
                
            except Exception as e:
                print(f"   ❌ Error processing {artist_name}: {str(e)[:100]}...")
                continue
        
        print(f"\n🎉 Data collection completed!")
        print(f"✅ Successfully processed: {successful_collections}/{len(artist_list)} artists")
        
        if self.db:
            self.db.disconnect()

def main():
    """Main function to run the enhanced artist collection"""
    print("🎵 Enhanced Artist Data Collector")
    print("Integrates Spotify, YouTube, and Last.fm")
    print("=" * 60)
    
    # Your original 26 artists
    artist_list = [
        "Taylor Swift", "Drake", "The Weeknd", "Ed Sheeran", "Post Malone",
        "Ariana Grande", "Justin Bieber", "Billie Eilish", "Dua Lipa", "Bad Bunny",
        "Kendrick Lamar", "Travis Scott", "J. Cole", "Eminem", "Kanye West",
        "Rihanna", "Beyoncé", "Lady Gaga", "Bruno Mars", "Coldplay",
        "Imagine Dragons", "Maroon 5", "Twenty One Pilots", "Panic! At The Disco",
        "Fall Out Boy", "Paramore"
    ]
    
    try:
        collector = EnhancedArtistCollector()
        collector.collect_data_for_artist_list(artist_list)
        
    except Exception as e:
        print(f"❌ Error in main execution: {str(e)}")

if __name__ == "__main__":
    main()
