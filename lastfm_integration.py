#!/usr/bin/env python3
"""
LastFM Integration for IK Music Platform
Provides additional music data and statistics from LastFM
"""

import pylast
import time
from typing import Dict, List, Optional, Any
from datetime import datetime, date
from loguru import logger
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

class LastFMCollector:
    """Collects data from LastFM API"""
    
    def __init__(self):
        self.api_key = os.getenv('LASTFM_API_KEY')
        self.api_secret = os.getenv('LASTFM_API_SECRET')
        
        if not self.api_key:
            logger.warning("⚠️ LastFM API key not found. Some features will be limited.")
            self.lastfm = None
        else:
            try:
                self.lastfm = pylast.LastFMNetwork(api_key=self.api_key, api_secret=self.api_secret)
                logger.info("✅ LastFM client initialized successfully")
            except Exception as e:
                logger.error(f"❌ Failed to initialize LastFM client: {e}")
                self.lastfm = None
        
        # Rate limiting: LastFM allows 5 requests per second
        self.last_request_time = 0
        self.min_request_interval = 0.2  # 200ms between requests
    
    def _rate_limit(self):
        """Ensure we don't exceed rate limits"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.min_request_interval:
            sleep_time = self.min_request_interval - time_since_last
            logger.debug(f"Rate limiting: sleeping for {sleep_time:.2f} seconds")
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
    
    def search_artist(self, artist_name: str) -> Optional[Dict[str, Any]]:
        """Search for artist on LastFM"""
        if not self.lastfm:
            logger.warning("LastFM client not available")
            return None
        
        self._rate_limit()
        
        try:
            logger.info(f"Searching LastFM for artist: {artist_name}")
            search_results = self.lastfm.search_for_artist(artist_name)
            
            if search_results and len(search_results) > 0:
                artist = search_results[0]
                return {
                    'name': artist.name,
                    'mbid': artist.mbid,
                    'url': artist.get_url(),
                    'listeners': artist.get_listener_count(),
                    'playcount': artist.get_playcount(),
                    'bio': artist.get_bio_summary() if hasattr(artist, 'get_bio_summary') else None,
                    'tags': [tag.item.name for tag in artist.get_top_tags()[:10]] if hasattr(artist, 'get_top_tags') else [],
                    'similar': [similar.item.name for similar in artist.get_similar()[:10]] if hasattr(artist, 'get_similar') else []
                }
            
            logger.warning(f"No LastFM results found for: {artist_name}")
            return None
            
        except Exception as e:
            logger.error(f"Error searching LastFM for {artist_name}: {e}")
            return None
    
    def get_artist_info(self, artist_name: str) -> Optional[Dict[str, Any]]:
        """Get comprehensive artist information from LastFM"""
        if not self.lastfm:
            logger.warning("LastFM client not available")
            return None
        
        self._rate_limit()
        
        try:
            logger.info(f"Getting LastFM info for artist: {artist_name}")
            artist = self.lastfm.get_artist(artist_name)
            
            # Get basic info
            artist_info = {
                'name': artist.name,
                'mbid': artist.mbid,
                'url': artist.get_url(),
                'listeners': artist.get_listener_count(),
                'playcount': artist.get_playcount(),
                'bio': artist.get_bio_summary() if hasattr(artist, 'get_bio_summary') else None,
                'tags': [],
                'similar_artists': [],
                'top_tracks': [],
                'top_albums': []
            }
            
            # Get tags
            try:
                tags = artist.get_top_tags()
                artist_info['tags'] = [tag.item.name for tag in tags[:15]]
            except Exception as e:
                logger.debug(f"Could not get tags for {artist_name}: {e}")
            
            # Get similar artists
            try:
                similar = artist.get_similar()
                artist_info['similar_artists'] = [similar_artist.item.name for similar_artist in similar[:10]]
            except Exception as e:
                logger.debug(f"Could not get similar artists for {artist_name}: {e}")
            
            # Get top tracks
            try:
                top_tracks = artist.get_top_tracks()
                artist_info['top_tracks'] = [
                    {
                        'name': track.item.title,
                        'playcount': track.item.get_playcount(),
                        'listeners': track.item.get_listener_count()
                    }
                    for track in top_tracks[:10]
                ]
            except Exception as e:
                logger.debug(f"Could not get top tracks for {artist_name}: {e}")
            
            # Get top albums
            try:
                top_albums = artist.get_top_albums()
                artist_info['top_albums'] = [
                    {
                        'name': album.item.title,
                        'playcount': album.item.get_playcount(),
                        'listeners': album.item.get_listener_count()
                    }
                    for album in top_albums[:10]
                ]
            except Exception as e:
                logger.debug(f"Could not get top albums for {artist_name}: {e}")
            
            return artist_info
            
        except Exception as e:
            logger.error(f"Error getting LastFM info for {artist_name}: {e}")
            return None
    
    def get_track_info(self, artist_name: str, track_name: str) -> Optional[Dict[str, Any]]:
        """Get track information from LastFM"""
        if not self.lastfm:
            logger.warning("LastFM client not available")
            return None
        
        self._rate_limit()
        
        try:
            logger.info(f"Getting LastFM track info: {track_name} by {artist_name}")
            track = self.lastfm.get_track(artist_name, track_name)
            
            return {
                'name': track.title,
                'artist': track.artist.name,
                'mbid': track.mbid,
                'url': track.get_url(),
                'listeners': track.get_listener_count(),
                'playcount': track.get_playcount(),
                'tags': [tag.item.name for tag in track.get_top_tags()[:10]] if hasattr(track, 'get_top_tags') else [],
                'wiki': track.get_wiki_summary() if hasattr(track, 'get_wiki_summary') else None
            }
            
        except Exception as e:
            logger.error(f"Error getting LastFM track info for {track_name}: {e}")
            return None
    
    def get_album_info(self, artist_name: str, album_name: str) -> Optional[Dict[str, Any]]:
        """Get album information from LastFM"""
        if not self.lastfm:
            logger.warning("LastFM client not available")
            return None
        
        self._rate_limit()
        
        try:
            logger.info(f"Getting LastFM album info: {album_name} by {artist_name}")
            album = self.lastfm.get_album(artist_name, album_name)
            
            return {
                'name': album.title,
                'artist': album.artist.name,
                'mbid': album.mbid,
                'url': album.get_url(),
                'listeners': album.get_listener_count(),
                'playcount': album.get_playcount(),
                'tags': [tag.item.name for tag in album.get_top_tags()[:10]] if hasattr(album, 'get_top_tags') else [],
                'wiki': album.get_wiki_summary() if hasattr(album, 'get_wiki_summary') else None
            }
            
        except Exception as e:
            logger.error(f"Error getting LastFM album info for {album_name}: {e}")
            return None
    
    def get_artist_chart_data(self, artist_name: str, period: str = '7day') -> Optional[Dict[str, Any]]:
        """Get chart data for an artist over time"""
        if not self.lastfm:
            logger.warning("LastFM client not available")
            return None
        
        self._rate_limit()
        
        try:
            logger.info(f"Getting LastFM chart data for {artist_name} ({period})")
            artist = self.lastfm.get_artist(artist_name)
            
            # Get weekly track chart
            try:
                weekly_tracks = artist.get_weekly_track_charts()
                track_data = [
                    {
                        'track': track.item.title,
                        'playcount': track.item.get_playcount(),
                        'rank': track.rank
                    }
                    for track in weekly_tracks[:20]
                ]
            except Exception as e:
                logger.debug(f"Could not get weekly track chart for {artist_name}: {e}")
                track_data = []
            
            # Get weekly album chart
            try:
                weekly_albums = artist.get_weekly_album_charts()
                album_data = [
                    {
                        'album': album.item.title,
                        'playcount': album.item.get_playcount(),
                        'rank': album.rank
                    }
                    for album in weekly_albums[:20]
                ]
            except Exception as e:
                logger.debug(f"Could not get weekly album chart for {artist_name}: {e}")
                album_data = []
            
            return {
                'artist': artist_name,
                'period': period,
                'tracks': track_data,
                'albums': album_data,
                'total_track_plays': sum(track['playcount'] for track in track_data),
                'total_album_plays': sum(album['playcount'] for album in album_data)
            }
            
        except Exception as e:
            logger.error(f"Error getting LastFM chart data for {artist_name}: {e}")
            return None
    
    def get_global_charts(self, limit: int = 50) -> Optional[Dict[str, Any]]:
        """Get global LastFM charts"""
        if not self.lastfm:
            logger.warning("LastFM client not available")
            return None
        
        self._rate_limit()
        
        try:
            logger.info("Getting LastFM global charts")
            
            # Get top artists
            top_artists = self.lastfm.get_top_artists(limit=limit)
            artists_data = [
                {
                    'name': artist.item.name,
                    'listeners': artist.item.get_listener_count(),
                    'playcount': artist.item.get_playcount(),
                    'mbid': artist.item.mbid
                }
                for artist in top_artists
            ]
            
            # Get top tracks
            top_tracks = self.lastfm.get_top_tracks(limit=limit)
            tracks_data = [
                {
                    'name': track.item.title,
                    'artist': track.item.artist.name,
                    'listeners': track.item.get_listener_count(),
                    'playcount': track.item.get_playcount()
                }
                for track in top_tracks
            ]
            
            return {
                'artists': artists_data,
                'tracks': tracks_data,
                'generated_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error getting LastFM global charts: {e}")
            return None

def main():
    """Test the LastFM integration"""
    print("🎵 Testing LastFM Integration")
    print("=" * 40)
    
    collector = LastFMCollector()
    
    if not collector.lastfm:
        print("❌ LastFM client not available. Please set LASTFM_API_KEY in your .env file")
        return
    
    # Test with a known artist
    test_artists = ["Bad Bunny", "Taylor Swift", "Drake"]
    
    for artist_name in test_artists:
        print(f"\n🔍 Testing with artist: {artist_name}")
        print("-" * 30)
        
        try:
            # Get basic artist info
            artist_info = collector.get_artist_info(artist_name)
            
            if artist_info:
                print(f"✅ Successfully collected LastFM data for {artist_name}")
                print(f"   👥 Listeners: {artist_info.get('listeners', 'N/A'):,}")
                print(f"   🎵 Total Plays: {artist_info.get('playcount', 'N/A'):,}")
                print(f"   🏷️  Tags: {len(artist_info.get('tags', []))}")
                print(f"   🎭 Similar Artists: {len(artist_info.get('similar_artists', []))}")
                print(f"   🎼 Top Tracks: {len(artist_info.get('top_tracks', []))}")
                print(f"   💿 Top Albums: {len(artist_info.get('top_albums', []))}")
            else:
                print(f"❌ Failed to collect data for {artist_name}")
                
        except Exception as e:
            print(f"❌ Error testing {artist_name}: {e}")
        
        print()  # Add spacing between artists
    
    print("🎯 LastFM integration test completed!")
    print("=" * 40)

if __name__ == "__main__":
    main()
