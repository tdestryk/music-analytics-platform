#!/usr/bin/env python3
"""
Supabase Integration for IK Music Fantasy Platform
Handles database operations and data synchronization
"""

import os
import json
import logging
from datetime import datetime, date
from typing import Dict, List, Optional, Any
import pandas as pd
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('supabase_integration.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class SupabaseIntegration:
    """Handles integration with Supabase database"""
    
    def __init__(self):
        self.supabase_url = os.getenv('SUPABASE_URL')
        self.supabase_key = os.getenv('SUPABASE_ANON_KEY')
        self.supabase_client = None
        
        # Initialize Supabase client
        try:
            from supabase import create_client, Client
            
            if self.supabase_url and self.supabase_key:
                self.supabase_client = create_client(self.supabase_url, self.supabase_key)
                logger.info("✅ Supabase client initialized successfully")
            else:
                logger.error("❌ Missing Supabase credentials")
                logger.info("Please add SUPABASE_URL and SUPABASE_ANON_KEY to your .env file")
                
        except ImportError:
            logger.error("❌ Supabase not installed. Install with: pip install supabase")
    
    def test_connection(self) -> bool:
        """Test the Supabase connection"""
        if not self.supabase_client:
            return False
        
        try:
            # Try to fetch a simple query
            response = self.supabase_client.table('artists').select('name').limit(1).execute()
            logger.info("✅ Supabase connection successful")
            return True
        except Exception as e:
            logger.error(f"❌ Supabase connection failed: {str(e)}")
            return False
    
    def get_artist_id(self, artist_name: str) -> Optional[str]:
        """Get artist ID from database by name"""
        if not self.supabase_client:
            return None
        
        try:
            response = self.supabase_client.table('artists').select('id').eq('name', artist_name).execute()
            if response.data:
                return response.data[0]['id']
            return None
        except Exception as e:
            logger.error(f"❌ Error getting artist ID for {artist_name}: {str(e)}")
            return None
    
    def insert_artist_stats(self, artist_name: str, stats_data: Dict[str, Any]) -> bool:
        """Insert artist statistics into the database"""
        if not self.supabase_client:
            return False
        
        try:
            # Get artist ID
            artist_id = self.get_artist_id(artist_name)
            if not artist_id:
                logger.error(f"Artist {artist_name} not found in database")
                return False
            
            # Prepare stats data
            stats_record = {
                'artist_id': artist_id,
                'collection_date': date.today().isoformat(),
                'spotify_followers': stats_data.get('spotify', {}).get('followers'),
                'spotify_popularity': stats_data.get('spotify', {}).get('popularity'),
                'youtube_subscribers': stats_data.get('youtube', {}).get('subscriber_count'),
                'youtube_video_count': stats_data.get('youtube', {}).get('video_count'),
                'youtube_view_count': stats_data.get('youtube', {}).get('view_count'),
                'instagram_followers': stats_data.get('social_media', {}).get('instagram_followers'),
                'twitter_followers': stats_data.get('social_media', {}).get('twitter_followers'),
                'facebook_followers': stats_data.get('social_media', {}).get('facebook_followers')
            }
            
            # Insert stats
            response = self.supabase_client.table('artist_stats').upsert(stats_record).execute()
            
            if response.data:
                logger.info(f"✅ Inserted stats for {artist_name}")
                return True
            else:
                logger.error(f"❌ Failed to insert stats for {artist_name}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error inserting stats for {artist_name}: {str(e)}")
            return False
    
    def insert_tracks(self, artist_name: str, tracks_data: List[Dict[str, Any]]) -> bool:
        """Insert artist tracks into the database"""
        if not self.supabase_client or not tracks_data:
            return False
        
        try:
            artist_id = self.get_artist_id(artist_name)
            if not artist_id:
                return False
            
            # Prepare tracks data
            tracks_records = []
            for track in tracks_data:
                track_record = {
                    'artist_id': artist_id,
                    'name': track['name'],
                    'spotify_id': track.get('track_url', '').split('/')[-1] if track.get('track_url') else None,
                    'spotify_url': track.get('track_url'),
                    'popularity': track.get('popularity'),
                    'duration_ms': track.get('duration_ms')
                }
                tracks_records.append(track_record)
            
            # Insert tracks
            response = self.supabase_client.table('tracks').upsert(tracks_records).execute()
            
            if response.data:
                logger.info(f"✅ Inserted {len(tracks_records)} tracks for {artist_name}")
                return True
            else:
                logger.error(f"❌ Failed to insert tracks for {artist_name}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error inserting tracks for {artist_name}: {str(e)}")
            return False
    
    def insert_albums(self, artist_name: str, albums_data: List[Dict[str, Any]]) -> bool:
        """Insert artist albums into the database"""
        if not self.supabase_client or not albums_data:
            return False
        
        try:
            artist_id = self.get_artist_id(artist_name)
            if not artist_id:
                return False
            
            # Prepare albums data
            albums_records = []
            for album in albums_data:
                album_record = {
                    'artist_id': artist_id,
                    'name': album['name'],
                    'spotify_id': album.get('album_url', '').split('/')[-1] if album.get('album_url') else None,
                    'spotify_url': album.get('album_url'),
                    'album_type': album.get('album_type'),
                    'release_date': album.get('release_date')
                }
                albums_records.append(album_record)
            
            # Insert albums
            response = self.supabase_client.table('albums').upsert(albums_records).execute()
            
            if response.data:
                logger.info(f"✅ Inserted {len(albums_records)} albums for {artist_name}")
                return True
            else:
                logger.error(f"❌ Failed to insert albums for {artist_name}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error inserting albums for {artist_name}: {str(e)}")
            return False
    
    def insert_youtube_videos(self, artist_name: str, videos_data: List[Dict[str, Any]]) -> bool:
        """Insert YouTube videos into the database"""
        if not self.supabase_client or not videos_data:
            return False
        
        try:
            artist_id = self.get_artist_id(artist_name)
            if not artist_id:
                return False
            
            # Prepare videos data
            videos_records = []
            for video in videos_data:
                video_record = {
                    'artist_id': artist_id,
                    'title': video['title'],
                    'youtube_id': video['video_id'],
                    'youtube_url': f"https://www.youtube.com/watch?v={video['video_id']}",
                    'published_at': video['published_at'],
                    'view_count': video.get('view_count', 0)
                }
                videos_records.append(video_record)
            
            # Insert videos
            response = self.supabase_client.table('youtube_videos').upsert(videos_records).execute()
            
            if response.data:
                logger.info(f"✅ Inserted {len(videos_records)} videos for {artist_name}")
                return True
            else:
                logger.error(f"❌ Failed to insert videos for {artist_name}")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error inserting videos for {artist_name}: {str(e)}")
            return False
    
    def sync_artist_data(self, artist_name: str, complete_data: Dict[str, Any]) -> bool:
        """Sync all data for an artist to the database"""
        if not self.supabase_client:
            return False
        
        try:
            logger.info(f"🔄 Syncing data for {artist_name}...")
            
            success = True
            
            # Insert stats
            if not self.insert_artist_stats(artist_name, complete_data):
                success = False
            
            # Insert tracks
            spotify_data = complete_data.get('spotify', {})
            if spotify_data.get('top_tracks'):
                if not self.insert_tracks(artist_name, spotify_data['top_tracks']):
                    success = False
            
            # Insert albums
            if spotify_data.get('recent_albums'):
                if not self.insert_albums(artist_name, spotify_data['recent_albums']):
                    success = False
            
            # Insert YouTube videos
            youtube_data = complete_data.get('youtube', {})
            if youtube_data.get('recent_videos'):
                if not self.insert_youtube_videos(artist_name, youtube_data['recent_videos']):
                    success = False
            
            if success:
                logger.info(f"✅ Successfully synced all data for {artist_name}")
            else:
                logger.warning(f"⚠️ Some data failed to sync for {artist_name}")
            
            return success
            
        except Exception as e:
            logger.error(f"❌ Error syncing data for {artist_name}: {str(e)}")
            return False
    
    def get_artist_overview(self) -> List[Dict[str, Any]]:
        """Get overview of all artists with their latest stats"""
        if not self.supabase_client:
            return []
        
        try:
            response = self.supabase_client.table('artist_overview').select('*').execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"❌ Error getting artist overview: {str(e)}")
            return []
    
    def get_fantasy_standings(self, league_name: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get fantasy league standings"""
        if not self.supabase_client:
            return []
        
        try:
            query = self.supabase_client.table('fantasy_standings').select('*')
            
            if league_name:
                query = query.eq('league_name', league_name)
            
            response = query.execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"❌ Error getting fantasy standings: {str(e)}")
            return []
    
    def execute_query(self, query: str, params: tuple = None) -> List[Dict[str, Any]]:
        """Execute a raw SQL query (compatibility method)"""
        if not self.supabase_client:
            return []
        
        try:
            # For now, return empty results to avoid breaking the app
            # This can be enhanced later with proper SQL execution
            logger.warning(f"⚠️ Raw SQL queries not yet supported: {query}")
            return []
        except Exception as e:
            logger.error(f"❌ Error executing query: {str(e)}")
            return []
    
    def disconnect(self):
        """Disconnect from database (compatibility method)"""
        # Supabase client handles connection automatically
        pass

def main():
    """Main function to test Supabase integration"""
    integration = SupabaseIntegration()
    
    if not integration.test_connection():
        logger.error("❌ Cannot proceed without Supabase connection")
        return
    
    # Test getting artist overview
    logger.info("📊 Getting artist overview...")
    overview = integration.get_artist_overview()
    
    if overview:
        logger.info(f"✅ Found {len(overview)} artists in database")
        for artist in overview[:3]:  # Show first 3
            print(f"   {artist['name']}: {artist.get('total_followers', 0)} total followers")
    else:
        logger.warning("⚠️ No artists found in database")
    
    # Test getting fantasy standings
    logger.info("🏆 Getting fantasy standings...")
    standings = integration.get_fantasy_standings()
    
    if standings:
        logger.info(f"✅ Found {len(standings)} fantasy team records")
    else:
        logger.info("ℹ️ No fantasy standings found (expected for new database)")

if __name__ == "__main__":
    main()
