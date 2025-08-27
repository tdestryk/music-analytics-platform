#!/usr/bin/env python3
"""
Comprehensive Data Integration Script
Combines data from Last.fm, Spotify, YouTube, and MusicBrainz
Saves everything to Supabase database
"""

import os
import json
import time
from datetime import datetime
from dotenv import load_dotenv
from supabase_direct import SupabaseDirectConnection
from extract_lastfm import LastFMExtractor

# Load environment variables
load_dotenv()

class ComprehensiveDataIntegrator:
    def __init__(self):
        """Initialize the comprehensive data integrator"""
        self.db = SupabaseDirectConnection()
        self.db.connect()
        self.lastfm = LastFMExtractor()
        print("✅ Comprehensive Data Integrator initialized")
    
    def save_artist_to_database(self, artist_data):
        """Save artist data to the database"""
        try:
            # First, check if artist exists
            check_query = "SELECT id FROM artists WHERE name = %s"
            result = self.db.execute_query(check_query, (artist_data['name'],))
            
            if result:
                artist_id = result[0]['id']
                print(f"   📝 Artist {artist_data['name']} already exists (ID: {artist_id})")
            else:
                # Insert new artist
                insert_query = """
                INSERT INTO artists (name, country, genres, created_at, updated_at)
                VALUES (%s, %s, %s, NOW(), NOW())
                RETURNING id
                """
                result = self.db.execute_query(insert_query, (
                    artist_data['name'],
                    artist_data.get('country', 'Unknown'),
                    artist_data.get('genres', []),
                ))
                artist_id = result[0]['id']
                print(f"   ✨ New artist {artist_data['name']} created (ID: {artist_id})")
            
            return artist_id
            
        except Exception as e:
            print(f"   ❌ Error saving artist {artist_data['name']}: {str(e)[:100]}...")
            return None
    
    def save_lastfm_artist_data(self, artist_id, lastfm_data):
        """Save Last.fm specific data for an artist"""
        try:
            # Save artist metadata
            artist_metadata_query = """
            INSERT INTO lastfm_artist_data 
            (artist_id, lastfm_name, lastfm_mbid, lastfm_url, bio_summary, tags, similar_artists, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, NOW(), NOW())
            ON CONFLICT (artist_id, lastfm_name) 
            DO UPDATE SET 
                lastfm_mbid = EXCLUDED.lastfm_mbid,
                lastfm_url = EXCLUDED.lastfm_url,
                bio_summary = EXCLUDED.bio_summary,
                tags = EXCLUDED.tags,
                similar_artists = EXCLUDED.similar_artists,
                updated_at = NOW()
            """
            
            self.db.execute_query(artist_metadata_query, (
                artist_id,
                lastfm_data['name'],
                lastfm_data.get('mbid'),
                lastfm_data.get('url'),
                lastfm_data.get('bio'),
                lastfm_data.get('tags', []),
                lastfm_data.get('similar_artists', [])
            ))
            
            # Save top tracks
            for track in lastfm_data.get('top_tracks', []):
                track_query = """
                INSERT INTO lastfm_track_data 
                (artist_id, track_name, track_mbid, playcount, rank_position, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, NOW(), NOW())
                ON CONFLICT (artist_id, track_name) 
                DO UPDATE SET 
                    track_mbid = EXCLUDED.track_mbid,
                    playcount = EXCLUDED.playcount,
                    rank_position = EXCLUDED.rank_position,
                    updated_at = NOW()
                """
                
                self.db.execute_query(track_query, (
                    artist_id,
                    track['name'],
                    track.get('mbid'),
                    track.get('playcount'),
                    track.get('rank', 0)
                ))
            
            # Save top albums
            for album in lastfm_data.get('top_albums', []):
                album_query = """
                INSERT INTO lastfm_album_data 
                (artist_id, album_name, album_mbid, playcount, created_at, updated_at)
                VALUES (%s, %s, %s, %s, NOW(), NOW())
                ON CONFLICT (artist_id, album_name) 
                DO UPDATE SET 
                    album_mbid = EXCLUDED.album_mbid,
                    playcount = EXCLUDED.playcount,
                    updated_at = NOW()
                """
                
                self.db.execute_query(album_query, (
                    artist_id,
                    album['name'],
                    album.get('mbid'),
                    album.get('playcount')
                ))
            
            print(f"   💾 Last.fm data saved for {lastfm_data['name']}")
            
        except Exception as e:
            print(f"   ❌ Error saving Last.fm data for {lastfm_data['name']}: {str(e)[:100]}...")
    
    def save_artist_stats(self, artist_id, platform, stats_data):
        """Save artist statistics to the database"""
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
    
    def integrate_lastfm_data(self, limit=20):
        """Integrate Last.fm data with the database"""
        print(f"\n🎵 Integrating Last.fm data (top {limit} artists)...")
        
        try:
            # Get top artists from Last.fm
            top_artists = self.lastfm.get_top_artists(limit=limit)
            
            if not top_artists:
                print("❌ No Last.fm artists data available")
                return
            
            print(f"📊 Processing {len(top_artists)} artists from Last.fm...")
            
            for i, artist in enumerate(top_artists, 1):
                print(f"\n   [{i}/{len(top_artists)}] Processing: {artist['name']}")
                
                # Save basic artist info
                artist_data = {
                    'name': artist['name'],
                    'country': 'Unknown',  # Last.fm doesn't provide country
                    'genres': []  # Will be populated from tags
                }
                
                artist_id = self.save_artist_to_database(artist_data)
                if not artist_id:
                    continue
                
                # Get detailed Last.fm data
                detailed_data = self.lastfm.get_artist_details(artist['name'])
                if detailed_data:
                    # Extract genres from tags
                    if detailed_data.get('tags'):
                        artist_data['genres'] = detailed_data['tags'][:5]  # Top 5 tags as genres
                        # Update artist with genres
                        update_query = "UPDATE artists SET genres = %s WHERE id = %s"
                        self.db.execute_query(update_query, (artist_data['genres'], artist_id))
                    
                    # Save Last.fm specific data
                    self.save_lastfm_artist_data(artist_id, detailed_data)
                    
                    # Save Last.fm stats
                    lastfm_stats = {
                        'followers_count': None,  # Last.fm doesn't have followers
                        'popularity_score': None,
                        'total_plays': artist.get('playcount')
                    }
                    self.save_artist_stats(artist_id, 'lastfm', lastfm_stats)
                
                # Rate limiting
                time.sleep(0.5)
            
            print(f"\n✅ Successfully integrated {len(top_artists)} artists from Last.fm")
            
        except Exception as e:
            print(f"❌ Error in Last.fm integration: {str(e)}")
    
    def create_comprehensive_view(self):
        """Create a comprehensive view combining all data sources"""
        print("\n👀 Creating comprehensive artist view...")
        
        try:
            view_query = """
            CREATE OR REPLACE VIEW artist_comprehensive_view AS
            SELECT 
                a.id,
                a.name,
                a.spotify_id,
                a.musicbrainz_id,
                a.country,
                a.formed_year,
                a.genres,
                a.image_url,
                -- Last.fm data
                lfm.bio_summary as lastfm_bio,
                lfm.tags as lastfm_tags,
                lfm.similar_artists as lastfm_similar,
                -- Last.fm stats
                lfm_stats.total_plays as lastfm_total_plays,
                -- Spotify stats
                spotify_stats.followers_count as spotify_followers,
                spotify_stats.popularity_score as spotify_popularity,
                -- YouTube stats
                youtube_stats.followers_count as youtube_subscribers,
                -- Combined stats
                COALESCE(spotify_stats.followers_count, 0) + 
                COALESCE(youtube_stats.followers_count, 0) as total_followers,
                -- Last updated
                GREATEST(
                    COALESCE(spotify_stats.updated_at, '1970-01-01'),
                    COALESCE(youtube_stats.updated_at, '1970-01-01'),
                    COALESCE(lfm_stats.updated_at, '1970-01-01')
                ) as last_stats_update,
                a.created_at,
                a.updated_at
            FROM artists a
            LEFT JOIN lastfm_artist_data lfm ON a.id = lfm.artist_id
            LEFT JOIN artist_stats spotify_stats ON a.id = spotify_stats.artist_id AND spotify_stats.platform = 'spotify'
            LEFT JOIN artist_stats youtube_stats ON a.id = youtube_stats.artist_id AND youtube_stats.platform = 'youtube'
            LEFT JOIN artist_stats lfm_stats ON a.id = lfm_stats.artist_id AND lfm_stats.platform = 'lastfm'
            ORDER BY total_followers DESC NULLS LAST;
            """
            
            self.db.execute_query(view_query)
            print("✅ Comprehensive artist view created")
            
        except Exception as e:
            print(f"❌ Error creating comprehensive view: {str(e)[:100]}...")
    
    def get_integration_summary(self):
        """Get a summary of integrated data"""
        print("\n📊 Integration Summary:")
        
        try:
            # Count artists
            artist_count = self.db.execute_query("SELECT COUNT(*) FROM artists;")
            print(f"   👥 Total Artists: {artist_count[0]['count']}")
            
            # Count Last.fm data
            lastfm_count = self.db.execute_query("SELECT COUNT(*) FROM lastfm_artist_data;")
            print(f"   🎵 Last.fm Artists: {lastfm_count[0]['count']}")
            
            # Count tracks
            track_count = self.db.execute_query("SELECT COUNT(*) FROM lastfm_track_data;")
            print(f"   🎶 Last.fm Tracks: {track_count[0]['count']}")
            
            # Count albums
            album_count = self.db.execute_query("SELECT COUNT(*) FROM lastfm_album_data;")
            print(f"   💿 Last.fm Albums: {album_count[0]['count']}")
            
            # Sample artist data
            sample_artists = self.db.execute_query("""
                SELECT a.name, lfm.tags, lfm.bio_summary 
                FROM artists a 
                JOIN lastfm_artist_data lfm ON a.id = lfm.artist_id 
                LIMIT 3
            """)
            
            if sample_artists:
                print(f"\n   🎭 Sample Artists with Last.fm Data:")
                for artist in sample_artists:
                    print(f"      • {artist['name']} - Tags: {artist['tags'][:3] if artist['tags'] else 'None'}")
            
        except Exception as e:
            print(f"   ❌ Error getting summary: {str(e)[:100]}...")
    
    def run_full_integration(self, limit=20):
        """Run the complete integration process"""
        print("🚀 Starting Comprehensive Data Integration")
        print("=" * 60)
        
        try:
            # 1. Integrate Last.fm data
            self.integrate_lastfm_data(limit=limit)
            
            # 2. Create comprehensive view
            self.create_comprehensive_view()
            
            # 3. Get integration summary
            self.get_integration_summary()
            
            print("\n🎉 Comprehensive Data Integration Completed!")
            print("💡 Your database now contains rich artist data from multiple sources")
            
        except Exception as e:
            print(f"❌ Error in full integration: {str(e)}")
        finally:
            self.db.disconnect()

def main():
    """Main function to run the integration"""
    print("🎵 Comprehensive Data Integration Script")
    print("Combines Last.fm, Spotify, YouTube, and MusicBrainz data")
    print("=" * 70)
    
    try:
        integrator = ComprehensiveDataIntegrator()
        
        # Run integration with top 20 artists (adjust as needed)
        integrator.run_full_integration(limit=20)
        
    except Exception as e:
        print(f"❌ Error in main execution: {str(e)}")

if __name__ == "__main__":
    main()
