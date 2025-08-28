#!/usr/bin/env python3
"""
MusicBrainz Integration for IK Music Platform
Provides comprehensive artist data from the open music encyclopedia
"""

import requests
import time
import json
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, date
from dataclasses import dataclass
import urllib.parse

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class MusicBrainzArtist:
    """MusicBrainz artist data structure"""
    id: str
    name: str
    type: Optional[str] = None
    gender: Optional[str] = None
    country: Optional[str] = None
    begin_date: Optional[str] = None
    end_date: Optional[str] = None
    begin_area: Optional[str] = None
    end_area: Optional[str] = None
    aliases: List[str] = None
    tags: List[str] = None
    genres: List[str] = None
    disambiguation: Optional[str] = None

@dataclass
class MusicBrainzRelease:
    """MusicBrainz release data structure"""
    id: str
    title: str
    type: Optional[str] = None
    status: Optional[str] = None
    release_date: Optional[str] = None
    country: Optional[str] = None
    label: Optional[str] = None
    barcode: Optional[str] = None
    track_count: int = 0

@dataclass
class MusicBrainzRecording:
    """MusicBrainz recording data structure"""
    id: str
    title: str
    length: Optional[int] = None
    isrc: Optional[str] = None

class MusicBrainzCollector:
    """Collects data from MusicBrainz API"""
    
    def __init__(self, user_agent: str = "IKMusic/1.0.0 (your-email@domain.com)"):
        self.base_url = "https://musicbrainz.org/ws/2"
        self.headers = {
            "User-Agent": user_agent,
            "Accept": "application/json"
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
        # Rate limiting: 1 request per second
        self.last_request_time = 0
        self.min_request_interval = 1.0
    
    def _rate_limit(self):
        """Ensure we don't exceed rate limits"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.min_request_interval:
            sleep_time = self.min_request_interval - time_since_last
            logger.info(f"Rate limiting: sleeping for {sleep_time:.2f} seconds")
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
    
    def search_artist(self, name: str) -> Optional[MusicBrainzArtist]:
        """Search for artist by name"""
        self._rate_limit()
        
        url = f"{self.base_url}/artist/"
        params = {
            "query": f'name:"{name}"',
            "fmt": "json"
        }
        
        try:
            logger.info(f"Searching MusicBrainz for artist: {name}")
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            if data.get("artists"):
                artist_data = data["artists"][0]
                return self._parse_artist(artist_data)
            
            logger.warning(f"No artist found for: {name}")
            return None
            
        except requests.RequestException as e:
            logger.error(f"Error searching for artist {name}: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error searching for artist {name}: {e}")
            return None
    
    def get_artist_details(self, artist_id: str) -> Optional[Dict[str, Any]]:
        """Get comprehensive artist details"""
        self._rate_limit()
        
        url = f"{self.base_url}/artist/{artist_id}"
        params = {
            "fmt": "json",
            "inc": "releases+recordings+tags+genres+aliases"
        }
        
        try:
            logger.info(f"Getting detailed artist info for ID: {artist_id}")
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            return response.json()
            
        except requests.RequestException as e:
            logger.error(f"Error getting artist details for {artist_id}: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error getting artist details for {artist_id}: {e}")
            return None
    
    def get_artist_releases(self, artist_id: str) -> Optional[Dict[str, Any]]:
        """Get artist releases separately"""
        self._rate_limit()
        
        url = f"{self.base_url}/release/"
        params = {
            "artist": artist_id,
            "fmt": "json",
            "limit": 100
        }
        
        try:
            logger.info(f"Getting releases for artist ID: {artist_id}")
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            return response.json()
            
        except requests.RequestException as e:
            logger.error(f"Error getting releases for artist {artist_id}: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error getting releases for artist {artist_id}: {e}")
            return None
    
    def get_release_details(self, release_id: str) -> Optional[Dict[str, Any]]:
        """Get release details with tracks"""
        self._rate_limit()
        
        url = f"{self.base_url}/release/{release_id}"
        params = {
            "fmt": "json",
            "inc": "recordings+artists+labels"
        }
        
        try:
            logger.info(f"Getting release details for ID: {release_id}")
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            return response.json()
            
        except requests.RequestException as e:
            logger.error(f"Error getting release details for {release_id}: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error getting release details for {release_id}: {e}")
            return None
    
    def _parse_artist(self, artist_data: Dict[str, Any]) -> MusicBrainzArtist:
        """Parse raw artist data into structured format"""
        try:
            # Extract aliases
            aliases = []
            if artist_data.get("aliases"):
                aliases = [alias.get("name", "") for alias in artist_data["aliases"]]
            
            # Extract tags
            tags = []
            if artist_data.get("tags"):
                tags = [tag.get("name", "") for tag in artist_data["tags"]]
            
            # Extract genres
            genres = []
            if artist_data.get("genres"):
                genres = [genre.get("name", "") for genre in artist_data["genres"]]
            
            return MusicBrainzArtist(
                id=artist_data.get("id", ""),
                name=artist_data.get("name", ""),
                type=artist_data.get("type"),
                gender=artist_data.get("gender"),
                country=artist_data.get("country"),
                begin_date=artist_data.get("begin-date"),
                end_date=artist_data.get("end-date"),
                begin_area=artist_data.get("begin-area", {}).get("name") if artist_data.get("begin-area") else None,
                end_area=artist_data.get("end-area", {}).get("name") if artist_data.get("end-area") else None,
                aliases=aliases,
                tags=tags,
                genres=genres,
                disambiguation=artist_data.get("disambiguation")
            )
        except Exception as e:
            logger.error(f"Error parsing artist data: {e}")
            return None
    
    def _parse_release(self, release_data: Dict[str, Any]) -> MusicBrainzRelease:
        """Parse raw release data into structured format"""
        try:
            return MusicBrainzRelease(
                id=release_data.get("id", ""),
                title=release_data.get("title", ""),
                type=release_data.get("release-group", {}).get("type") if release_data.get("release-group") else None,
                status=release_data.get("status"),
                release_date=release_data.get("date"),
                country=release_data.get("country"),
                label=release_data.get("label-info", [{}])[0].get("label", {}).get("name") if release_data.get("label-info") else None,
                barcode=release_data.get("barcode"),
                track_count=len(release_data.get("media", [{}])[0].get("tracks", [])) if release_data.get("media") else 0
            )
        except Exception as e:
            logger.error(f"Error parsing release data: {e}")
            return None
    
    def _parse_recording(self, recording_data: Dict[str, Any]) -> MusicBrainzRecording:
        """Parse raw recording data into structured format"""
        try:
            return MusicBrainzRecording(
                id=recording_data.get("id", ""),
                title=recording_data.get("title", ""),
                length=recording_data.get("length"),
                isrc=recording_data.get("isrcs", [None])[0] if recording_data.get("isrcs") else None
            )
        except Exception as e:
            logger.error(f"Error parsing recording data: {e}")
            return None

class MusicBrainzSync:
    """Synchronizes MusicBrainz data with local database"""
    
    def __init__(self, collector: MusicBrainzCollector):
        self.collector = collector
        self.sync_stats = {
            "artists_synced": 0,
            "releases_synced": 0,
            "recordings_synced": 0,
            "errors": 0
        }
    
    def sync_artist(self, artist_name: str) -> Optional[Dict[str, Any]]:
        """Sync complete artist data from MusicBrainz"""
        try:
            logger.info(f"Starting sync for artist: {artist_name}")
            
            # Step 1: Search for artist
            artist = self.collector.search_artist(artist_name)
            if not artist:
                logger.warning(f"Artist not found in MusicBrainz: {artist_name}")
                return None
            
            # Step 2: Get basic artist information
            basic_details = self.collector.get_artist_details(artist.id)
            if not basic_details:
                logger.error(f"Could not get basic details for artist: {artist_name}")
                return None
            
            # Step 3: Get releases separately
            releases_data = self.collector.get_artist_releases(artist.id)
            
            # Step 4: Process the data
            processed_data = self._process_artist_data(basic_details, releases_data)
            
            # Step 5: Update sync statistics
            self.sync_stats["artists_synced"] += 1
            
            logger.info(f"Successfully synced artist: {artist_name}")
            return processed_data
            
        except Exception as e:
            logger.error(f"Error syncing artist {artist_name}: {e}")
            self.sync_stats["errors"] += 1
            return None
    
    def _process_artist_data(self, artist_data: Dict[str, Any], releases_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process raw artist data into structured format"""
        try:
            processed = {
                "basic_info": {
                    "id": artist_data.get("id"),
                    "name": artist_data.get("name"),
                    "type": artist_data.get("type"),
                    "gender": artist_data.get("gender"),
                    "country": artist_data.get("country"),
                    "begin_date": artist_data.get("begin-date"),
                    "end_date": artist_data.get("end-date"),
                    "disambiguation": artist_data.get("disambiguation")
                },
                "releases": [],
                "recordings": [],
                "tags": [],
                "genres": [],
                "aliases": []
            }
            
            # Process releases from separate API call
            if releases_data and releases_data.get("releases"):
                for release in releases_data["releases"]:
                    processed_release = self.collector._parse_release(release)
                    if processed_release:
                        processed["releases"].append(processed_release)
                        self.sync_stats["releases_synced"] += 1
            
            # Process recordings from basic artist data
            if artist_data.get("recordings"):
                for recording in artist_data["recordings"]:
                    processed_recording = self.collector._parse_recording(recording)
                    if processed_recording:
                        processed["recordings"].append(processed_recording)
                        self.sync_stats["recordings_synced"] += 1
            
            # Process tags
            if artist_data.get("tags"):
                processed["tags"] = [tag.get("name", "") for tag in artist_data["tags"]]
            
            # Process genres
            if artist_data.get("genres"):
                processed["genres"] = [genre.get("name", "") for genre in artist_data["genres"]]
            
            # Process aliases
            if artist_data.get("aliases"):
                processed["aliases"] = [alias.get("name", "") for alias in artist_data["aliases"]]
            
            return processed
            
        except Exception as e:
            logger.error(f"Error processing artist data: {e}")
            return None
    
    def get_sync_stats(self) -> Dict[str, int]:
        """Get current synchronization statistics"""
        return self.sync_stats.copy()

def main():
    """Test the MusicBrainz integration"""
    print("🎵 Testing MusicBrainz Integration")
    print("=" * 50)
    
    # Initialize collector
    collector = MusicBrainzCollector()
    sync = MusicBrainzSync(collector)
    
    # Test with a known artist
    test_artists = ["Bad Bunny", "Taylor Swift", "The Beatles"]
    
    for artist_name in test_artists:
        print(f"\n🔍 Testing with artist: {artist_name}")
        print("-" * 30)
        
        # Sync artist data
        result = sync.sync_artist(artist_name)
        
        if result:
            print(f"✅ Successfully synced: {artist_name}")
            print(f"   📊 Releases: {len(result.get('releases', []))}")
            print(f"   🎵 Recordings: {len(result.get('recordings', []))}")
            print(f"   🏷️  Tags: {len(result.get('tags', []))}")
            print(f"   🌍 Genres: {len(result.get('genres', []))}")
        else:
            print(f"❌ Failed to sync: {artist_name}")
    
    # Show final statistics
    print("\n📈 Final Sync Statistics:")
    print("=" * 50)
    stats = sync.get_sync_stats()
    for key, value in stats.items():
        print(f"   {key.replace('_', ' ').title()}: {value}")

if __name__ == "__main__":
    main()
