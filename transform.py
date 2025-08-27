#!/usr/bin/env python3
"""
Data Transformation and Analysis Pipeline
Loads data from database, transforms, merges, and loads back
"""

import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from dotenv import load_dotenv
import logging
from typing import Dict, List, Optional, Tuple
import warnings

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Suppress pandas warnings
warnings.filterwarnings('ignore', category=FutureWarning)
warnings.filterwarnings('ignore', category=UserWarning)

class MusicDataTransformer:
    """Transforms and analyzes music data from multiple sources"""
    
    def __init__(self, db_connection):
        """Initialize with database connection"""
        self.db = db_connection
        self.raw_data = {}
        self.transformed_data = {}
        self.merged_data = None
        
    def load_data_from_database(self) -> Dict[str, pd.DataFrame]:
        """Load data from database using pd.read_sql"""
        logger.info("🔄 Loading data from database...")
        
        try:
            # Load artists data
            artists_query = """
            SELECT 
                id, name, spotify_id, country, genres, image_url, 
                created_at, updated_at
            FROM artists
            """
            artists_df = pd.read_sql(artists_query, self.db.connection)
            self.raw_data['artists'] = artists_df
            logger.info(f"✅ Loaded {len(artists_df)} artists")
            
            # Load artist stats
            stats_query = """
            SELECT 
                id, artist_id, platform, followers_count, popularity_score, 
                total_plays, collected_at, created_at, updated_at
            FROM artist_stats
            """
            stats_df = pd.read_sql(stats_query, self.db.connection)
            self.raw_data['stats'] = stats_df
            logger.info(f"✅ Loaded {len(stats_df)} artist stats")
            
            # Load Last.fm data
            lastfm_query = """
            SELECT 
                id, artist_id, lastfm_name, lastfm_mbid, bio_summary, 
                tags, similar_artists, created_at, updated_at
            FROM lastfm_artist_data
            """
            lastfm_df = pd.read_sql(lastfm_query, self.db.connection)
            self.raw_data['lastfm'] = lastfm_df
            logger.info(f"✅ Loaded {len(lastfm_df)} Last.fm records")
            
            # Load track data
            tracks_query = """
            SELECT 
                id, artist_id, spotify_id, name, popularity, 
                created_at, updated_at
            FROM tracks
            """
            tracks_df = pd.read_sql(tracks_query, self.db.connection)
            self.raw_data['tracks'] = tracks_df
            logger.info(f"✅ Loaded {len(tracks_df)} tracks")
            
            # Load album data
            albums_query = """
            SELECT 
                id, artist_id, spotify_id, name, release_date, 
                created_at, updated_at
            FROM albums
            """
            albums_df = pd.read_sql(albums_query, self.db.connection)
            self.raw_data['albums'] = albums_df
            logger.info(f"✅ Loaded {len(albums_df)} albums")
            
            return self.raw_data
            
        except Exception as e:
            logger.error(f"❌ Error loading data from database: {str(e)}")
            raise
    
    def normalize_data_formats(self) -> Dict[str, pd.DataFrame]:
        """Normalize and standardize data formats"""
        logger.info("🔧 Normalizing data formats...")
        
        try:
            # Normalize artists data
            if 'artists' in self.raw_data:
                df = self.raw_data['artists'].copy()
                
                # Standardize names
                df['name'] = df['name'].str.strip().str.title()
                
                # Handle genres (convert to list if string)
                df['genres'] = df['genres'].apply(lambda x: 
                    x if isinstance(x, list) else 
                    [g.strip() for g in str(x).split(',')] if pd.notna(x) else []
                )
                
                # Standardize country
                df['country'] = df['country'].fillna('Unknown').str.strip().str.title()
                
                # Convert dates
                df['created_at'] = pd.to_datetime(df['created_at'])
                df['updated_at'] = pd.to_datetime(df['updated_at'])
                
                self.transformed_data['artists'] = df
                logger.info("✅ Normalized artists data")
            
            # Normalize stats data
            if 'stats' in self.raw_data:
                df = self.raw_data['stats'].copy()
                
                # Standardize platform names
                df['platform'] = df['platform'].str.lower().str.strip()
                
                # Handle numeric columns
                df['followers_count'] = pd.to_numeric(df['followers_count'], errors='coerce')
                df['popularity_score'] = pd.to_numeric(df['popularity_score'], errors='coerce')
                df['total_plays'] = pd.to_numeric(df['total_plays'], errors='coerce')
                
                # Convert dates
                df['collected_at'] = pd.to_datetime(df['collected_at'])
                df['created_at'] = pd.to_datetime(df['created_at'])
                df['updated_at'] = pd.to_datetime(df['updated_at'])
                
                self.transformed_data['stats'] = df
                logger.info("✅ Normalized stats data")
            
            # Normalize Last.fm data
            if 'lastfm' in self.raw_data:
                df = self.raw_data['lastfm'].copy()
                
                # Standardize names
                df['lastfm_name'] = df['lastfm_name'].str.strip().str.title()
                
                # Handle tags (convert to list if string)
                df['tags'] = df['tags'].apply(lambda x: 
                    x if isinstance(x, list) else 
                    [t.strip() for t in str(x).split(',')] if pd.notna(x) else []
                )
                
                # Handle similar artists
                df['similar_artists'] = df['similar_artists'].apply(lambda x: 
                    x if isinstance(x, list) else 
                    [a.strip() for a in str(x).split(',')] if pd.notna(x) else []
                )
                
                # Convert dates
                df['created_at'] = pd.to_datetime(df['created_at'])
                df['updated_at'] = pd.to_datetime(df['updated_at'])
                
                self.transformed_data['lastfm'] = df
                logger.info("✅ Normalized Last.fm data")
            
            # Normalize tracks data
            if 'tracks' in self.raw_data:
                df = self.raw_data['tracks'].copy()
                
                # Standardize names
                df['name'] = df['name'].str.strip().str.title()
                
                # Handle popularity
                df['popularity'] = pd.to_numeric(df['popularity'], errors='coerce')
                
                # Convert dates
                df['created_at'] = pd.to_datetime(df['created_at'])
                df['updated_at'] = pd.to_datetime(df['updated_at'])
                
                self.transformed_data['tracks'] = df
                logger.info("✅ Normalized tracks data")
            
            # Normalize albums data
            if 'albums' in self.raw_data:
                df = self.raw_data['albums'].copy()
                
                # Standardize names
                df['name'] = df['name'].str.strip().str.title()
                
                # Handle release dates
                df['release_date'] = pd.to_datetime(df['release_date'], errors='coerce')
                
                # Convert dates
                df['created_at'] = pd.to_datetime(df['created_at'])
                df['updated_at'] = pd.to_datetime(df['updated_at'])
                
                self.transformed_data['albums'] = df
                logger.info("✅ Normalized albums data")
            
            return self.transformed_data
            
        except Exception as e:
            logger.error(f"❌ Error normalizing data: {str(e)}")
            raise
    
    def merge_datasets(self) -> pd.DataFrame:
        """Merge datasets using pandas merge operations"""
        logger.info("🔗 Merging datasets...")
        
        try:
            # Start with artists as the base
            if 'artists' not in self.transformed_data:
                raise ValueError("Artists data not found")
            
            merged_df = self.transformed_data['artists'].copy()
            
            # Merge with stats data
            if 'stats' in self.transformed_data:
                # Pivot stats to wide format (one row per artist)
                stats_pivot = self.transformed_data['stats'].pivot_table(
                    index='artist_id',
                    columns='platform',
                    values=['followers_count', 'popularity_score', 'total_plays'],
                    aggfunc='first'
                )
                
                # Flatten column names
                stats_pivot.columns = [f"{col[1]}_{col[0]}" for col in stats_pivot.columns]
                stats_pivot.reset_index(inplace=True)
                
                # Merge with artists
                merged_df = pd.merge(
                    merged_df, 
                    stats_pivot, 
                    left_on='id', 
                    right_on='artist_id', 
                    how='left'
                )
                logger.info("✅ Merged stats data")
            
            # Merge with Last.fm data
            if 'lastfm' in self.transformed_data:
                lastfm_agg = self.transformed_data['lastfm'].groupby('artist_id').agg({
                    'tags': lambda x: list(set([tag for tags in x if tags for tag in tags])),
                    'bio_summary': 'first',
                    'similar_artists': lambda x: list(set([artist for artists in x if artists for artist in artists])),
                    'lastfm_mbid': 'first'
                }).reset_index()
                
                merged_df = pd.merge(
                    merged_df, 
                    lastfm_agg, 
                    left_on='id', 
                    right_on='artist_id', 
                    how='left'
                )
                logger.info("✅ Merged Last.fm data")
            
            # Merge with tracks data
            if 'tracks' in self.transformed_data and len(self.transformed_data['tracks']) > 0:
                tracks_agg = self.transformed_data['tracks'].groupby('artist_id').agg({
                    'name': list,
                    'popularity': ['mean', 'max', 'count']
                }).reset_index()
                
                # Flatten column names
                tracks_agg.columns = [f"tracks_{col[1]}" if col[1] else col[0] for col in tracks_agg.columns]
                tracks_agg = tracks_agg.rename(columns={'tracks_': 'artist_id'})
                
                # Drop the artist_id column from tracks_agg before merging
                tracks_agg = tracks_agg.drop('artist_id', axis=1)
                
                merged_df = pd.merge(
                    merged_df, 
                    tracks_agg, 
                    left_index=True,
                    right_index=True, 
                    how='left'
                )
                logger.info("✅ Merged tracks data")
            else:
                # Add empty track columns if no tracks data
                merged_df['tracks_name'] = [[] for _ in range(len(merged_df))]
                merged_df['tracks_mean'] = 0
                merged_df['tracks_max'] = 0
                merged_df['tracks_count'] = 0
                logger.info("ℹ️  No tracks data to merge, added empty columns")
            
            # Merge with albums data
            if 'albums' in self.transformed_data and len(self.transformed_data['albums']) > 0:
                albums_agg = self.transformed_data['albums'].groupby('artist_id').agg({
                    'name': list,
                    'release_date': ['min', 'max', 'count']
                }).reset_index()
                
                # Flatten column names
                albums_agg.columns = [f"albums_{col[1]}" if col[1] else col[0] for col in albums_agg.columns]
                albums_agg = albums_agg.rename(columns={'albums_': 'artist_id'})
                
                # Drop the artist_id column from albums_agg before merging
                albums_agg = albums_agg.drop('artist_id', axis=1)
                
                merged_df = pd.merge(
                    merged_df, 
                    albums_agg, 
                    left_index=True,
                    right_index=True, 
                    how='left'
                )
                logger.info("✅ Merged albums data")
            else:
                # Add empty album columns if no albums data
                merged_df['albums_name'] = [[] for _ in range(len(merged_df))]
                merged_df['albums_release_date_min'] = pd.Timestamp('1900-01-01')
                merged_df['albums_release_date_max'] = pd.Timestamp('1900-01-01')
                merged_df['albums_count'] = 0
                logger.info("ℹ️  No albums data to merge, added empty columns")
            
            self.merged_data = merged_df
            logger.info(f"✅ Successfully merged data: {len(merged_df)} artists")
            return merged_df
            
        except Exception as e:
            logger.error(f"❌ Error merging datasets: {str(e)}")
            raise
    
    def handle_missing_values(self) -> pd.DataFrame:
        """Fill missing values with appropriate defaults"""
        logger.info("🔧 Handling missing values...")
        
        try:
            if self.merged_data is None:
                raise ValueError("No merged data available")
            
            df = self.merged_data.copy()
            
            # Fill numeric columns
            numeric_columns = df.select_dtypes(include=[np.number]).columns
            for col in numeric_columns:
                if 'count' in col.lower() or 'plays' in col.lower():
                    df[col] = df[col].fillna(0)
                elif 'popularity' in col.lower() or 'score' in col.lower():
                    df[col] = df[col].fillna(50)  # Middle popularity score
                else:
                    df[col] = df[col].fillna(0)
            
            # Fill string columns
            df['country'] = df['country'].fillna('Unknown')
            
            # Fill list columns with empty lists
            list_columns = ['genres', 'tags', 'similar_artists', 'tracks_name', 'albums_name']
            for col in list_columns:
                if col in df.columns:
                    df[col] = df[col].apply(lambda x: x if isinstance(x, list) and len(x) > 0 else [])
            
            # Fill date columns
            df['albums_release_date_min'] = df['albums_release_date_min'].fillna(pd.Timestamp('1900-01-01'))
            df['albums_release_date_max'] = df['albums_release_date_max'].fillna(pd.Timestamp('1900-01-01'))
            
            self.merged_data = df
            logger.info("✅ Handled missing values")
            return df
            
        except Exception as e:
            logger.error(f"❌ Error handling missing values: {str(e)}")
            raise
    
    def compute_derived_stats(self) -> pd.DataFrame:
        """Compute derived statistics and metrics"""
        logger.info("📊 Computing derived statistics...")
        
        try:
            if self.merged_data is None:
                raise ValueError("No merged data available")
            
            df = self.merged_data.copy()
            
            # Total engagement across platforms
            engagement_cols = [col for col in df.columns if 'followers_count' in col or 'total_plays' in col]
            df['total_engagement'] = df[engagement_cols].sum(axis=1, skipna=True)
            
            # Average popularity across platforms
            popularity_cols = [col for col in df.columns if 'popularity_score' in col]
            if popularity_cols:
                df['avg_popularity'] = df[popularity_cols].mean(axis=1, skipna=True)
            
            # Total track count
            df['total_tracks'] = df['tracks_count'].fillna(0)
            
            # Total album count
            df['total_albums'] = df['albums_count'].fillna(0)
            
            # Genre diversity (number of unique genres)
            df['genre_diversity'] = df['genres'].apply(lambda x: len(set(x)) if x else 0)
            
            # Tag diversity (number of unique tags)
            df['tag_diversity'] = df['tags'].apply(lambda x: len(set(x)) if x else 0)
            
            # Career length (years between first and last album)
            df['career_length_years'] = (
                (df['albums_release_date_max'] - df['albums_release_date_min']).dt.days / 365.25
            ).fillna(0)
            
            # Engagement per track
            df['engagement_per_track'] = np.where(
                df['total_tracks'] > 0,
                df['total_engagement'] / df['total_tracks'],
                0
            )
            
            # Engagement per album
            df['engagement_per_album'] = np.where(
                df['total_albums'] > 0,
                df['total_engagement'] / df['total_albums'],
                0
            )
            
            # Platform presence (how many platforms have data)
            platform_cols = [col for col in df.columns if 'followers_count' in col or 'total_plays' in col]
            df['platform_presence'] = df[platform_cols].notna().sum(axis=1)
            
            # Overall artist score (weighted combination of metrics)
            df['overall_score'] = (
                df['total_engagement'] * 0.3 +
                df['avg_popularity'].fillna(50) * 0.2 +
                df['genre_diversity'] * 0.1 +
                df['tag_diversity'] * 0.1 +
                df['total_tracks'] * 0.1 +
                df['total_albums'] * 0.1 +
                df['career_length_years'] * 0.1
            )
            
            self.merged_data = df
            logger.info("✅ Computed derived statistics")
            return df
            
        except Exception as e:
            logger.error(f"❌ Error computing derived stats: {str(e)}")
            raise
    
    def validate_data(self) -> bool:
        """Validate data quality and integrity"""
        logger.info("✅ Validating data...")
        
        try:
            if self.merged_data is None:
                raise ValueError("No merged data available")
            
            df = self.merged_data
            
            # Check for duplicates (excluding list columns that can't be hashed)
            non_list_columns = [col for col in df.columns if df[col].dtype != 'object' or not df[col].apply(lambda x: isinstance(x, list)).any()]
            if non_list_columns:
                duplicates = df[non_list_columns].duplicated().sum()
                assert duplicates == 0, f"Found {duplicates} duplicate rows"
                logger.info("✅ No duplicate rows found")
            
            # Check for missing critical data
            critical_missing = df['name'].isna().sum()
            assert critical_missing == 0, f"Found {critical_missing} missing artist names"
            logger.info("✅ No missing artist names")
            
            # Check data types
            assert df['name'].dtype == 'object', "Artist names should be strings"
            if 'total_engagement' in df.columns:
                assert df['total_engagement'].dtype in ['int64', 'float64'], "Total engagement should be numeric"
            logger.info("✅ Data types are correct")
            
            # Check value ranges
            if 'total_engagement' in df.columns:
                assert (df['total_engagement'] >= 0).all(), "Engagement values should be non-negative"
            if 'avg_popularity' in df.columns:
                assert (df['avg_popularity'].fillna(0) >= 0).all(), "Popularity scores should be non-negative"
            logger.info("✅ Value ranges are valid")
            
            # Check for reasonable data
            assert len(df) > 0, "Dataset should not be empty"
            assert len(df) <= 1000, "Dataset should have reasonable size"
            logger.info("✅ Dataset size is reasonable")
            
            logger.info("✅ All data validation checks passed")
            return True
            
        except AssertionError as e:
            logger.error(f"❌ Data validation failed: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"❌ Error during validation: {str(e)}")
            return False
    
    def load_merged_data_to_db(self, table_name: str = 'artists_enhanced') -> bool:
        """Load processed data back to database"""
        logger.info(f"💾 Loading merged data to database table: {table_name}")
        
        try:
            if self.merged_data is None:
                raise ValueError("No merged data available")
            
            # Clean up column names for database
            df = self.merged_data.copy()
            
            # Remove problematic columns and rename for database compatibility
            columns_to_drop = ['artist_id', 'tracks_artist_id', 'albums_artist_id']
            df = df.drop(columns=[col for col in columns_to_drop if col in df.columns])
            
            # Convert list columns to JSON strings for database storage
            list_columns = ['genres', 'tags', 'similar_artists', 'tracks_name', 'albums_name']
            for col in list_columns:
                if col in df.columns:
                    df[col] = df[col].apply(lambda x: str(x) if isinstance(x, list) else x)
            
            # Create the enhanced table
            create_table_query = f"""
            CREATE TABLE IF NOT EXISTS {table_name} (
                id SERIAL PRIMARY KEY,
                artist_id INTEGER REFERENCES artists(id),
                name VARCHAR(255) NOT NULL,
                spotify_id VARCHAR(255),
                country VARCHAR(100),
                genres TEXT,
                image_url TEXT,
                total_engagement BIGINT,
                avg_popularity FLOAT,
                total_tracks INTEGER,
                total_albums INTEGER,
                genre_diversity INTEGER,
                tag_diversity INTEGER,
                career_length_years FLOAT,
                engagement_per_track FLOAT,
                engagement_per_album FLOAT,
                platform_presence INTEGER,
                overall_score FLOAT,
                created_at TIMESTAMP DEFAULT NOW()
            )
            """
            
            self.db.execute_query(create_table_query)
            logger.info(f"✅ Created table: {table_name}")
            
            # Insert data
            for _, row in df.iterrows():
                insert_query = f"""
                INSERT INTO {table_name} (
                    artist_id, name, spotify_id, country, genres, image_url,
                    total_engagement, avg_popularity, total_tracks, total_albums,
                    genre_diversity, tag_diversity, career_length_years,
                    engagement_per_track, engagement_per_album, platform_presence, overall_score
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
                )
                """
                
                values = (
                    row['id'], row['name'], row['spotify_id'], row['country'], 
                    str(row['genres']), row['image_url'], row['total_engagement'],
                    row['avg_popularity'], row['total_tracks'], row['total_albums'],
                    row['genre_diversity'], row['tag_diversity'], row['career_length_years'],
                    row['engagement_per_track'], row['engagement_per_album'], 
                    row['platform_presence'], row['overall_score']
                )
                
                self.db.execute_query(insert_query, values)
            
            logger.info(f"✅ Successfully loaded {len(df)} records to {table_name}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Error loading data to database: {str(e)}")
            return False
    
    def run_full_pipeline(self) -> bool:
        """Run the complete data transformation pipeline"""
        logger.info("🚀 Starting full data transformation pipeline...")
        
        try:
            # Step 1: Load data
            self.load_data_from_database()
            
            # Step 2: Normalize formats
            self.normalize_data_formats()
            
            # Step 3: Merge datasets
            self.merge_datasets()
            
            # Step 4: Handle missing values
            self.handle_missing_values()
            
            # Step 5: Compute derived stats
            self.compute_derived_stats()
            
            # Step 6: Validate data
            if not self.validate_data():
                raise ValueError("Data validation failed")
            
            # Step 7: Load to database
            success = self.load_merged_data_to_db()
            
            if success:
                logger.info("🎉 Full pipeline completed successfully!")
                return True
            else:
                logger.error("❌ Pipeline failed at database loading step")
                return False
                
        except Exception as e:
            logger.error(f"❌ Pipeline failed: {str(e)}")
            return False
    
    def get_summary_stats(self) -> Dict:
        """Get summary statistics of the transformed data"""
        if self.merged_data is None:
            return {}
        
        df = self.merged_data
        
        summary = {
            'total_artists': len(df),
            'total_engagement': df['total_engagement'].sum(),
            'avg_popularity': df['avg_popularity'].mean(),
            'total_tracks': df['total_tracks'].sum(),
            'total_albums': df['total_albums'].sum(),
            'avg_genre_diversity': df['genre_diversity'].mean(),
            'avg_tag_diversity': df['tag_diversity'].mean(),
            'avg_career_length': df['career_length_years'].mean(),
            'top_artists_by_score': df.nlargest(5, 'overall_score')[['name', 'overall_score']].to_dict('records')
        }
        
        return summary

def main():
    """Main function to run the transformation pipeline"""
    print("🎵 Music Data Transformation Pipeline")
    print("=" * 50)
    
    try:
        # Import database connection
        from supabase_direct import SupabaseDirectConnection
        
        # Initialize database connection
        db = SupabaseDirectConnection()
        db.connect()
        print("✅ Database connected")
        
        # Create transformer
        transformer = MusicDataTransformer(db)
        
        # Run full pipeline
        success = transformer.run_full_pipeline()
        
        if success:
            print("\n🎉 Pipeline completed successfully!")
            
            # Show summary stats
            summary = transformer.get_summary_stats()
            print("\n📊 Summary Statistics:")
            print(f"   • Total Artists: {summary.get('total_artists', 0)}")
            print(f"   • Total Engagement: {summary.get('total_engagement', 0):,}")
            print(f"   • Average Popularity: {summary.get('avg_popularity', 0):.1f}")
            print(f"   • Total Tracks: {summary.get('total_tracks', 0):,}")
            print(f"   • Total Albums: {summary.get('total_albums', 0):,}")
            
            print("\n🏆 Top 5 Artists by Overall Score:")
            for artist in summary.get('top_artists_by_score', []):
                print(f"   • {artist['name']}: {artist['overall_score']:.1f}")
            
        else:
            print("\n❌ Pipeline failed")
        
        # Clean up
        db.disconnect()
        
    except Exception as e:
        print(f"❌ Error in main execution: {str(e)}")

if __name__ == "__main__":
    main()
