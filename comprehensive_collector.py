#!/usr/bin/env python3
"""
Comprehensive Music Data Collector
Integrates all data sources and saves directly to Supabase database
"""

import os
import asyncio
import time
from typing import Dict, List, Any, Optional
from datetime import datetime, date
from loguru import logger
from dotenv import load_dotenv

# Import our integrations
from supabase_direct import SupabaseDirectConnection
from musicbrainz_integration import MusicBrainzCollector, MusicBrainzSync
from lastfm_integration import LastFMCollector
from enhanced_data_collector import MusicDataCollector

# Load environment variables
load_dotenv()

class ComprehensiveMusicCollector:
    """Collects data from all sources and saves to database"""
    
    def __init__(self):
        # Initialize database connection
        self.db = SupabaseDirectConnection()
        
        # Initialize data collectors
        self.spotify_collector = MusicDataCollector()
        self.musicbrainz_collector = MusicBrainzCollector()
        self.musicbrainz_sync = MusicBrainzSync(self.musicbrainz_collector)
        self.lastfm_collector = LastFMCollector()
        
        # Collection statistics
        self.collection_stats = {
            'artists_processed': 0,
            'spotify_data_collected': 0,
            'youtube_data_collected': 0,
            'musicbrainz_data_collected': 0,
            'lastfm_data_collected': 0,
            'database_inserts': 0,
            'errors': 0
        }
        
        logger.info("✅ Comprehensive Music Collector initialized")
    
    def collect_all_artist_data(self, artist_name: str, spotify_id: str = None, youtube_channel_id: str = None) -> Optional[Dict[str, Any]]:
        """Collect comprehensive data for a single artist from all sources"""
        try:
            logger.info(f"🎯 Starting comprehensive data collection for: {artist_name}")
            
            comprehensive_data = {
                'artist_name': artist_name,
                'collection_timestamp': datetime.now().isoformat(),
                'data_sources': [],
                'errors': []
            }
            
            # Step 1: Collect Spotify data
            if spotify_id:
                try:
                    spotify_data = self.spotify_collector.collect_spotify_data(artist_name)
                    if spotify_data:
                        comprehensive_data['spotify'] = spotify_data
                        comprehensive_data['data_sources'].append('spotify')
                        self.collection_stats['spotify_data_collected'] += 1
                        logger.info(f"✅ Spotify data collected for {artist_name}")
                    else:
                        comprehensive_data['errors'].append('spotify_failed')
                except Exception as e:
                    logger.error(f"❌ Spotify collection failed for {artist_name}: {e}")
                    comprehensive_data['errors'].append(f'spotify_error: {str(e)}')
            
            # Step 2: Collect YouTube data
            if youtube_channel_id:
                try:
                    youtube_data = self.spotify_collector.collect_youtube_data(youtube_channel_id)
                    if youtube_data:
                        comprehensive_data['youtube'] = youtube_data
                        comprehensive_data['data_sources'].append('youtube')
                        self.collection_stats['youtube_data_collected'] += 1
                        logger.info(f"✅ YouTube data collected for {artist_name}")
                    else:
                        comprehensive_data['errors'].append('youtube_failed')
                except Exception as e:
                    logger.error(f"❌ YouTube collection failed for {artist_name}: {e}")
                    comprehensive_data['errors'].append(f'youtube_error: {str(e)}')
            
            # Step 3: Collect MusicBrainz data
            try:
                musicbrainz_data = self.musicbrainz_sync.sync_artist(artist_name)
                if musicbrainz_data:
                    comprehensive_data['musicbrainz'] = musicbrainz_data
                    comprehensive_data['data_sources'].append('musicbrainz')
                    self.collection_stats['musicbrainz_data_collected'] += 1
                    logger.info(f"✅ MusicBrainz data collected for {artist_name}")
                else:
                    comprehensive_data['errors'].append('musicbrainz_failed')
            except Exception as e:
                logger.error(f"❌ MusicBrainz collection failed for {artist_name}: {e}")
                comprehensive_data['errors'].append(f'musicbrainz_error: {str(e)}')
            
            # Step 4: Collect LastFM data
            try:
                lastfm_data = self.lastfm_collector.get_artist_info(artist_name)
                if lastfm_data:
                    comprehensive_data['lastfm'] = lastfm_data
                    comprehensive_data['data_sources'].append('lastfm')
                    self.collection_stats['lastfm_data_collected'] += 1
                    logger.info(f"✅ LastFM data collected for {artist_name}")
                else:
                    comprehensive_data['errors'].append('lastfm_failed')
            except Exception as e:
                logger.error(f"❌ LastFM collection failed for {artist_name}: {e}")
                comprehensive_data['errors'].append(f'lastfm_error: {str(e)}')
            
            # Step 5: Save to database
            if self._save_artist_to_database(artist_name, comprehensive_data):
                self.collection_stats['database_inserts'] += 1
                logger.info(f"✅ Data saved to database for {artist_name}")
            else:
                comprehensive_data['errors'].append('database_save_failed')
                self.collection_stats['errors'] += 1
            
            self.collection_stats['artists_processed'] += 1
            return comprehensive_data
            
        except Exception as e:
            logger.error(f"❌ Comprehensive collection failed for {artist_name}: {e}")
            self.collection_stats['errors'] += 1
            return None
    
    def _save_artist_to_database(self, artist_name: str, comprehensive_data: Dict[str, Any]) -> bool:
        """Save comprehensive artist data to the database"""
        try:
            # Prepare artist data for database insertion
            artist_data = {
                'name': artist_name,
                'spotify_id': comprehensive_data.get('spotify', {}).get('id'),
                'youtube_channel_id': comprehensive_data.get('youtube', {}).get('channel_id'),
                'genres': comprehensive_data.get('spotify', {}).get('genres', []),
                'spotify_url': comprehensive_data.get('spotify', {}).get('spotify_url'),
                'youtube_url': comprehensive_data.get('youtube', {}).get('channel_url'),
                'country': comprehensive_data.get('musicbrainz', {}).get('basic_info', {}).get('country'),
                'formed_date': comprehensive_data.get('musicbrainz', {}).get('basic_info', {}).get('begin_date'),
                'is_active': True
            }
            
            # Insert or update artist
            artist_id = self.db.insert_artist(artist_data)
            if not artist_id:
                logger.error(f"❌ Failed to insert artist: {artist_name}")
                return False
            
            # Insert MusicBrainz data
            if 'musicbrainz' in comprehensive_data:
                musicbrainz_data = comprehensive_data['musicbrainz']
                if not self.db.insert_musicbrainz_data(artist_id, musicbrainz_data):
                    logger.warning(f"⚠️ Failed to insert MusicBrainz data for {artist_name}")
            
            # Insert Spotify stats
            if 'spotify' in comprehensive_data:
                spotify_data = comprehensive_data['spotify']
                spotify_stats = {
                    'followers_count': spotify_data.get('followers', 0),
                    'popularity_score': spotify_data.get('popularity', 0),
                    'raw_data': spotify_data
                }
                if not self.db.insert_artist_stats(artist_id, 'spotify', spotify_stats):
                    logger.warning(f"⚠️ Failed to insert Spotify stats for {artist_name}")
            
            # Insert YouTube stats
            if 'youtube' in comprehensive_data:
                youtube_data = comprehensive_data['youtube']
                youtube_stats = {
                    'followers_count': youtube_data.get('subscriber_count', 0),
                    'post_count': youtube_data.get('video_count', 0),
                    'view_count': youtube_data.get('view_count', 0),
                    'raw_data': youtube_data
                }
                if not self.db.insert_artist_stats(artist_id, 'youtube', youtube_stats):
                    logger.warning(f"⚠️ Failed to insert YouTube stats for {artist_name}")
            
            # Insert LastFM stats
            if 'lastfm' in comprehensive_data:
                lastfm_data = comprehensive_data['lastfm']
                lastfm_stats = {
                    'followers_count': lastfm_data.get('listeners', 0),
                    'post_count': len(lastfm_data.get('top_tracks', [])),
                    'raw_data': lastfm_data
                }
                if not self.db.insert_artist_stats(artist_id, 'lastfm', lastfm_stats):
                    logger.warning(f"⚠️ Failed to insert LastFM stats for {artist_name}")
            
            logger.info(f"✅ Successfully saved all data to database for {artist_name}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Database save failed for {artist_name}: {e}")
            return False
    
    def collect_from_artist_list(self, artist_list: List[Dict[str, str]]) -> Dict[str, Any]:
        """Collect data for multiple artists from a list"""
        logger.info(f"🚀 Starting batch collection for {len(artist_list)} artists")
        
        results = []
        start_time = time.time()
        
        for i, artist in enumerate(artist_list):
            logger.info(f"📊 Processing artist {i+1}/{len(artist_list)}: {artist['name']}")
            
            try:
                result = self.collect_all_artist_data(
                    artist_name=artist['name'],
                    spotify_id=artist.get('spotify_id'),
                    youtube_channel_id=artist.get('youtube_channel_id')
                )
                
                if result:
                    results.append(result)
                    logger.info(f"✅ Completed: {artist['name']}")
                else:
                    logger.error(f"❌ Failed: {artist['name']}")
                
                # Rate limiting between artists
                time.sleep(2)
                
            except Exception as e:
                logger.error(f"❌ Error processing {artist['name']}: {e}")
                self.collection_stats['errors'] += 1
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Compile final report
        final_report = {
            'total_artists': len(artist_list),
            'successful_collections': len(results),
            'failed_collections': len(artist_list) - len(results),
            'collection_duration_seconds': duration,
            'collection_stats': self.collection_stats.copy(),
            'results': results
        }
        
        logger.info(f"🎯 Batch collection completed in {duration:.2f} seconds")
        logger.info(f"📊 Final stats: {self.collection_stats}")
        
        return final_report
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get current collection statistics"""
        return self.collection_stats.copy()
    
    def reset_stats(self):
        """Reset collection statistics"""
        self.collection_stats = {
            'artists_processed': 0,
            'spotify_data_collected': 0,
            'youtube_data_collected': 0,
            'musicbrainz_data_collected': 0,
            'lastfm_data_collected': 0,
            'database_inserts': 0,
            'errors': 0
        }
        logger.info("🔄 Collection statistics reset")

def main():
    """Test the comprehensive collector"""
    print("🎵 Testing Comprehensive Music Collector")
    print("=" * 50)
    
    # Initialize collector
    collector = ComprehensiveMusicCollector()
    
    # Test with a few artists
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
    
    try:
        # Test comprehensive collection
        print("🔍 Testing comprehensive data collection...")
        report = collector.collect_from_artist_list(test_artists)
        
        print(f"\n📊 Collection Report:")
        print(f"   Total Artists: {report['total_artists']}")
        print(f"   Successful: {report['successful_collections']}")
        print(f"   Failed: {report['failed_collections']}")
        print(f"   Duration: {report['collection_duration_seconds']:.2f} seconds")
        
        print(f"\n📈 Collection Statistics:")
        stats = report['collection_stats']
        for key, value in stats.items():
            print(f"   {key.replace('_', ' ').title()}: {value}")
        
        print(f"\n🎯 Test completed successfully!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
    
    finally:
        # Clean up database connection
        collector.db.disconnect()
        print("🔌 Database connection closed")

if __name__ == "__main__":
    main()
