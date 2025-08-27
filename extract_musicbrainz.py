#!/usr/bin/env python3
"""
MusicBrainz Data Extraction Script
Extracts comprehensive artist data from MusicBrainz database
"""

import os
import time
import json
from datetime import datetime
from dotenv import load_dotenv
import musicbrainzngs
import pandas as pd
from typing import Dict, List, Optional

# Load environment variables
load_dotenv()

# Set up MusicBrainz with user agent
musicbrainzngs.set_useragent(
    os.getenv('MUSICBRAINZ_USER_AGENT', 'IK_Music_Platform/1.0.0'),
    version="1.0.0",
    contact="your-email@example.com"
)

class MusicBrainzExtractor:
    """Extracts data from MusicBrainz database"""
    
    def __init__(self):
        """Initialize the MusicBrainz extractor"""
        self.rate_limit_delay = 1.0  # 1 second between requests
        print("✅ MusicBrainz extractor initialized")
        print("   Rate limit: 1 request per second")
    
    def search_artist(self, artist_name: str) -> Optional[Dict]:
        """Search for an artist by name"""
        try:
            print(f"🔍 Searching for artist: {artist_name}")
            
            # Search for artist
            result = musicbrainzngs.search_artists(
                query=artist_name,
                limit=5
            )
            
            if result and 'artist-list' in result:
                artists = result['artist-list']
                if artists:
                    # Get the best match (usually first result)
                    best_match = artists[0]
                    
                    artist_data = {
                        'mbid': best_match.get('id'),
                        'name': best_match.get('name'),
                        'type': best_match.get('type'),
                        'country': best_match.get('country'),
                        'begin_date': best_match.get('begin-date'),
                        'end_date': best_match.get('end-date'),
                        'disambiguation': best_match.get('disambiguation')
                    }
                    
                    print(f"✅ Found artist: {artist_data['name']} (MBID: {artist_data['mbid']})")
                    return artist_data
            
            print(f"❌ No artist found for: {artist_name}")
            return None
            
        except Exception as e:
            print(f"❌ Error searching for {artist_name}: {str(e)}")
            return None
        finally:
            time.sleep(self.rate_limit_delay)
    
    def get_artist_details(self, mbid: str) -> Optional[Dict]:
        """Get detailed information about an artist by MBID"""
        try:
            print(f"📊 Getting details for artist MBID: {mbid}")
            
            # Get comprehensive artist information
            artist = musicbrainzngs.get_artist_by_id(
                mbid,
                includes=['releases', 'recordings', 'tags', 'aliases', 'ratings']
            )
            
            if artist:
                # Extract basic info
                artist_data = {
                    'mbid': mbid,
                    'name': artist.get('name'),
                    'type': artist.get('type'),
                    'country': artist.get('country'),
                    'begin_date': artist.get('begin-date'),
                    'end_date': artist.get('end-date'),
                    'disambiguation': artist.get('disambiguation'),
                    'gender': artist.get('gender'),
                    'tags': [],
                    'genres': [],
                    'aliases': [],
                    'releases': [],
                    'recordings': []
                }
                
                # Extract tags
                if 'tag-list' in artist:
                    artist_data['tags'] = [
                        tag['name'] for tag in artist['tag-list']
                    ]
                
                # Extract genres (from tags that are genre-like)
                if 'tag-list' in artist:
                    genre_tags = [tag['name'] for tag in artist['tag-list'] 
                                if tag['name'].lower() in ['pop', 'rock', 'hip hop', 'r&b', 'country', 'electronic', 'jazz', 'classical', 'folk', 'blues', 'reggae', 'punk', 'metal', 'indie', 'alternative']]
                    artist_data['genres'] = genre_tags
                
                # Extract aliases
                if 'alias-list' in artist:
                    artist_data['aliases'] = [
                        alias['name'] for alias in artist['alias-list']
                    ]
                
                # Extract releases
                if 'release-list' in artist:
                    artist_data['releases'] = [
                        {
                            'mbid': release.get('id'),
                            'title': release.get('title'),
                            'date': release.get('date'),
                            'country': release.get('country'),
                            'status': release.get('status')
                        }
                        for release in artist['release-list'][:20]  # Limit to 20 releases
                    ]
                
                # Extract recordings
                if 'recording-list' in artist:
                    artist_data['recordings'] = [
                        {
                            'mbid': recording.get('id'),
                            'title': recording.get('title'),
                            'length': recording.get('length')
                        }
                        for recording in artist['recording-list'][:20]  # Limit to 20 recordings
                    ]
                
                print(f"✅ Retrieved details for {artist_data['name']}")
                print(f"   Tags: {len(artist_data['tags'])}")
                print(f"   Genres: {len(artist_data['genres'])}")
                print(f"   Releases: {len(artist_data['releases'])}")
                print(f"   Recordings: {len(artist_data['recordings'])}")
                
                return artist_data
            
            return None
            
        except Exception as e:
            print(f"❌ Error getting details for MBID {mbid}: {str(e)}")
            return None
        finally:
            time.sleep(self.rate_limit_delay)
    
    def get_artist_relationships(self, mbid: str) -> List[Dict]:
        """Get artist relationships (collaborations, influences, etc.)"""
        try:
            print(f"🔗 Getting relationships for artist MBID: {mbid}")
            
            # Get artist with relationship information
            artist = musicbrainzngs.get_artist_by_id(
                mbid,
                includes=['artist-rels', 'url-rels']
            )
            
            relationships = []
            
            if artist and 'artist-relation-list' in artist:
                for rel in artist['artist-relation-list']:
                    relationship = {
                        'type': rel.get('type'),
                        'direction': rel.get('direction'),
                        'target_mbid': rel.get('target', {}).get('id'),
                        'target_name': rel.get('target', {}).get('name'),
                        'begin_date': rel.get('begin-date'),
                        'end_date': rel.get('end-date')
                    }
                    relationships.append(relationship)
            
            print(f"✅ Found {len(relationships)} relationships")
            return relationships
            
        except Exception as e:
            print(f"❌ Error getting relationships for MBID {mbid}: {str(e)}")
            return []
        finally:
            time.sleep(self.rate_limit_delay)
    
    def search_releases(self, artist_name: str) -> List[Dict]:
        """Search for releases by artist name"""
        try:
            print(f"💿 Searching for releases by: {artist_name}")
            
            result = musicbrainzngs.search_releases(
                query=f'artist:"{artist_name}"',
                limit=20
            )
            
            releases = []
            if result and 'release-list' in result:
                for release in result['release-list']:
                    release_data = {
                        'mbid': release.get('id'),
                        'title': release.get('title'),
                        'date': release.get('date'),
                        'country': release.get('country'),
                        'status': release.get('status'),
                        'packaging': release.get('packaging'),
                        'disambiguation': release.get('disambiguation')
                    }
                    releases.append(release_data)
            
            print(f"✅ Found {len(releases)} releases")
            return releases
            
        except Exception as e:
            print(f"❌ Error searching releases for {artist_name}: {str(e)}")
            return []
        finally:
            time.sleep(self.rate_limit_delay)
    
    def get_artist_statistics(self, mbid: str) -> Dict:
        """Get artist statistics and ratings"""
        try:
            print(f"📈 Getting statistics for artist MBID: {mbid}")
            
            # Get artist with rating information
            artist = musicbrainzngs.get_artist_by_id(
                mbid,
                includes=['ratings', 'tags']
            )
            
            stats = {
                'mbid': mbid,
                'rating_count': 0,
                'rating_value': 0,
                'tag_count': 0,
                'tag_votes': 0
            }
            
            if artist:
                # Get rating information
                if 'rating' in artist:
                    rating = artist['rating']
                    stats['rating_count'] = rating.get('votes-count', 0)
                    stats['rating_value'] = rating.get('value', 0)
                
                # Get tag information
                if 'tag-list' in artist:
                    stats['tag_count'] = len(artist['tag-list'])
                    stats['tag_votes'] = sum(
                        int(tag.get('count', 0)) for tag in artist['tag-list']
                    )
            
            print(f"✅ Retrieved statistics:")
            print(f"   Rating: {stats['rating_value']}/5 ({stats['rating_count']} votes)")
            print(f"   Tags: {stats['tag_count']} ({stats['tag_votes']} total votes)")
            
            return stats
            
        except Exception as e:
            print(f"❌ Error getting statistics for MBID {mbid}: {str(e)}")
            return {}
        finally:
            time.sleep(self.rate_limit_delay)
    
    def extract_comprehensive_data(self, artist_names: List[str]) -> List[Dict]:
        """Extract comprehensive data for a list of artists"""
        print(f"🚀 Starting comprehensive extraction for {len(artist_names)} artists")
        print("=" * 70)
        
        all_artists_data = []
        
        for i, artist_name in enumerate(artist_names, 1):
            print(f"\n[{i}/{len(artist_names)}] 🎵 Processing: {artist_name}")
            
            try:
                # Step 1: Search for artist
                artist_search = self.search_artist(artist_name)
                if not artist_search:
                    print(f"   ⚠️  Skipping {artist_name} - not found")
                    continue
                
                # Step 2: Get detailed information
                artist_details = self.get_artist_details(artist_search['mbid'])
                if not artist_details:
                    print(f"   ⚠️  Skipping {artist_name} - no details available")
                    continue
                
                # Step 3: Get relationships
                relationships = self.get_artist_relationships(artist_search['mbid'])
                
                # Step 4: Get statistics
                statistics = self.get_artist_statistics(artist_search['mbid'])
                
                # Step 5: Search for releases
                releases = self.search_releases(artist_name)
                
                # Combine all data
                comprehensive_data = {
                    'search_info': artist_search,
                    'details': artist_details,
                    'relationships': relationships,
                    'statistics': statistics,
                    'releases': releases,
                    'extracted_at': datetime.now().isoformat()
                }
                
                all_artists_data.append(comprehensive_data)
                print(f"   ✅ {artist_name} data extracted successfully")
                
            except Exception as e:
                print(f"   ❌ Error processing {artist_name}: {str(e)}")
                continue
        
        print(f"\n🎉 Extraction completed!")
        print(f"✅ Successfully processed: {len(all_artists_data)}/{len(artist_names)} artists")
        
        return all_artists_data
    
    def save_data_to_files(self, data: List[Dict], base_filename: str = "musicbrainz_data"):
        """Save extracted data to JSON and CSV files"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save full data as JSON
        json_filename = f"{base_filename}_{timestamp}.json"
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
        print(f"💾 Full data saved to: {json_filename}")
        
        # Create summary CSV
        summary_data = []
        for artist in data:
            summary = {
                'name': artist['details']['name'],
                'mbid': artist['details']['mbid'],
                'country': artist['details']['country'],
                'type': artist['details']['type'],
                'tag_count': len(artist['details']['tags']),
                'genre_count': len(artist['details']['genres']),
                'release_count': len(artist['details']['releases']),
                'recording_count': len(artist['details']['recordings']),
                'relationship_count': len(artist['relationships']),
                'rating_value': artist['statistics']['rating_value'],
                'rating_count': artist['statistics']['rating_count']
            }
            summary_data.append(summary)
        
        csv_filename = f"{base_filename}_summary_{timestamp}.csv"
        df = pd.DataFrame(summary_data)
        df.to_csv(csv_filename, index=False)
        print(f"💾 Summary data saved to: {csv_filename}")
        
        return json_filename, csv_filename

def main():
    """Main function to demonstrate MusicBrainz extraction"""
    print("🎵 MusicBrainz Data Extraction Script")
    print("=" * 50)
    
    # Test with a few artists
    test_artists = [
        "Taylor Swift",
        "Drake", 
        "The Weeknd",
        "Ed Sheeran",
        "Post Malone"
    ]
    
    try:
        extractor = MusicBrainzExtractor()
        
        # Extract comprehensive data
        data = extractor.extract_comprehensive_data(test_artists)
        
        if data:
            # Save to files
            json_file, csv_file = extractor.save_data_to_files(data)
            
            print(f"\n📁 Files created:")
            print(f"   • {json_file} - Full detailed data")
            print(f"   • {csv_file} - Summary statistics")
            
            # Show sample data
            print(f"\n📊 Sample data for {data[0]['details']['name']}:")
            print(f"   Tags: {', '.join(data[0]['details']['tags'][:5])}")
            print(f"   Genres: {', '.join(data[0]['details']['genres'][:3])}")
            print(f"   Releases: {len(data[0]['details']['releases'])}")
            print(f"   Relationships: {len(data[0]['relationships'])}")
        
    except Exception as e:
        print(f"❌ Error in main execution: {str(e)}")

if __name__ == "__main__":
    main()
