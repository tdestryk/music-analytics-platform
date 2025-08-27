#!/usr/bin/env python3
"""
Direct Supabase Database Connection
Connects directly to the PostgreSQL database, bypassing the API layer
"""

import os
import asyncio
import asyncpg
import psycopg2
from typing import Dict, List, Any, Optional, Union
from datetime import datetime, date
import json
from loguru import logger
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class SupabaseDirectConnection:
    """Direct connection to Supabase PostgreSQL database"""
    
    def __init__(self):
        self.connection_params = {
            'host': os.getenv('SUPABASE_HOST'),
            'port': os.getenv('SUPABASE_PORT', '5432'),
            'database': os.getenv('SUPABASE_DATABASE'),
            'user': os.getenv('SUPABASE_USER'),
            'password': os.getenv('SUPABASE_PASSWORD'),
            'sslmode': 'require'
        }
        
        # Validate connection parameters
        missing_params = [k for k, v in self.connection_params.items() if not v]
        if missing_params:
            raise ValueError(f"Missing required environment variables: {missing_params}")
        
        self.connection = None
        self.async_pool = None
        
        logger.info("✅ Supabase direct connection initialized")
    
    def connect(self):
        """Establish synchronous connection"""
        try:
            self.connection = psycopg2.connect(**self.connection_params)
            self.connection.autocommit = True
            logger.info("✅ Synchronous database connection established")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to connect to database: {e}")
            return False
    
    async def connect_async(self):
        """Establish asynchronous connection pool"""
        try:
            self.async_pool = await asyncpg.create_pool(**self.connection_params)
            logger.info("✅ Asynchronous database connection pool established")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to create async connection pool: {e}")
            return False
    
    def disconnect(self):
        """Close synchronous connection"""
        if self.connection:
            self.connection.close()
            logger.info("✅ Synchronous database connection closed")
    
    async def disconnect_async(self):
        """Close asynchronous connection pool"""
        if self.async_pool:
            await self.async_pool.close()
            logger.info("✅ Asynchronous database connection pool closed")
    
    def execute_query(self, query: str, params: tuple = None) -> Optional[List[Dict]]:
        """Execute a SELECT query and return results"""
        if not self.connection:
            if not self.connect():
                return None
        
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query, params)
                
                if cursor.description:  # SELECT query
                    columns = [desc[0] for desc in cursor.description]
                    results = []
                    for row in cursor.fetchall():
                        results.append(dict(zip(columns, row)))
                    return results
                else:  # INSERT, UPDATE, DELETE query
                    return [{"affected_rows": cursor.rowcount}]
                    
        except Exception as e:
            logger.error(f"❌ Query execution failed: {e}")
            logger.error(f"Query: {query}")
            logger.error(f"Params: {params}")
            return None
    
    def execute_many(self, query: str, params_list: List[tuple]) -> bool:
        """Execute the same query with multiple parameter sets"""
        if not self.connection:
            if not self.connect():
                return False
        
        try:
            with self.connection.cursor() as cursor:
                cursor.executemany(query, params_list)
                self.connection.commit()
                logger.info(f"✅ Executed {len(params_list)} queries successfully")
                return True
                
        except Exception as e:
            logger.error(f"❌ Batch execution failed: {e}")
            self.connection.rollback()
            return False
    
    async def execute_query_async(self, query: str, params: tuple = None) -> Optional[List[Dict]]:
        """Execute a query asynchronously"""
        if not self.async_pool:
            if not await self.connect_async():
                return None
        
        try:
            async with self.async_pool.acquire() as connection:
                if params:
                    result = await connection.fetch(query, *params)
                else:
                    result = await connection.fetch(query)
                
                # Convert to list of dictionaries
                if result:
                    return [dict(row) for row in result]
                return []
                
        except Exception as e:
            logger.error(f"❌ Async query execution failed: {e}")
            return None
    
    def insert_artist(self, artist_data: Dict[str, Any]) -> Optional[str]:
        """Insert a new artist into the database"""
        query = """
        INSERT INTO artists (
            name, spotify_id, musicbrainz_id, youtube_channel_id, 
            genres, spotify_url, youtube_url, instagram_handle, 
            twitter_handle, facebook_handle, website_url, bio, 
            country, formed_date, disbanded_date, is_active
        ) VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
        ) RETURNING id
        """
        
        params = (
            artist_data.get('name'),
            artist_data.get('spotify_id'),
            artist_data.get('musicbrainz_id'),
            artist_data.get('youtube_channel_id'),
            artist_data.get('genres', []),
            artist_data.get('spotify_url'),
            artist_data.get('youtube_url'),
            artist_data.get('instagram_handle'),
            artist_data.get('twitter_handle'),
            artist_data.get('facebook_handle'),
            artist_data.get('website_url'),
            artist_data.get('bio'),
            artist_data.get('country'),
            artist_data.get('formed_date'),
            artist_data.get('disbanded_date'),
            artist_data.get('is_active', True)
        )
        
        result = self.execute_query(query, params)
        if result and len(result) > 0:
            return result[0]['id']
        return None
    
    def insert_artist_stats(self, artist_id: str, platform: str, stats_data: Dict[str, Any]) -> bool:
        """Insert artist statistics"""
        query = """
        INSERT INTO artist_stats (
            artist_id, platform, followers_count, popularity_score,
            post_count, view_count, like_count, comment_count,
            engagement_rate, raw_data, collected_at
        ) VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
        )
        """
        
        params = (
            artist_id,
            platform,
            stats_data.get('followers_count', 0),
            stats_data.get('popularity_score', 0),
            stats_data.get('post_count', 0),
            stats_data.get('view_count', 0),
            stats_data.get('like_count', 0),
            stats_data.get('comment_count', 0),
            stats_data.get('engagement_rate', 0.0),
            json.dumps(stats_data.get('raw_data', {})),
            datetime.now()
        )
        
        result = self.execute_query(query, params)
        return result is not None
    
    def insert_musicbrainz_data(self, artist_id: str, musicbrainz_data: Dict[str, Any]) -> bool:
        """Insert MusicBrainz artist data"""
        query = """
        INSERT INTO musicbrainz_artist_data (
            artist_id, musicbrainz_id, disambiguation, type, gender,
            begin_date, end_date, begin_area, end_area, aliases,
            tags, raw_data, last_synced
        ) VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
        ) ON CONFLICT (musicbrainz_id) 
        DO UPDATE SET
            disambiguation = EXCLUDED.disambiguation,
            type = EXCLUDED.type,
            gender = EXCLUDED.gender,
            begin_date = EXCLUDED.begin_date,
            end_date = EXCLUDED.end_date,
            begin_area = EXCLUDED.begin_area,
            end_area = EXCLUDED.end_area,
            aliases = EXCLUDED.aliases,
            tags = EXCLUDED.tags,
            raw_data = EXCLUDED.raw_data,
            last_synced = EXCLUDED.last_synced
        """
        
        params = (
            artist_id,
            musicbrainz_data.get('musicbrainz_id'),
            musicbrainz_data.get('disambiguation'),
            musicbrainz_data.get('type'),
            musicbrainz_data.get('gender'),
            musicbrainz_data.get('formed_date'),
            musicbrainz_data.get('disbanded_date'),
            musicbrainz_data.get('begin_area'),
            musicbrainz_data.get('end_area'),
            musicbrainz_data.get('aliases', []),
            musicbrainz_data.get('musicbrainz_tags', []),
            json.dumps(musicbrainz_data.get('raw_musicbrainz_data', {})),
            datetime.now()
        )
        
        result = self.execute_query(query, params)
        return result is not None
    
    def get_artist_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """Get artist by name"""
        query = "SELECT * FROM artists WHERE name = %s"
        result = self.execute_query(query, (name,))
        return result[0] if result else None
    
    def get_artist_by_spotify_id(self, spotify_id: str) -> Optional[Dict[str, Any]]:
        """Get artist by Spotify ID"""
        query = "SELECT * FROM artists WHERE spotify_id = %s"
        result = self.execute_query(query, (spotify_id,))
        return result[0] if result else None
    
    def get_artist_stats(self, artist_id: str, platform: str = None) -> List[Dict[str, Any]]:
        """Get artist statistics"""
        if platform:
            query = "SELECT * FROM artist_stats WHERE artist_id = %s AND platform = %s ORDER BY collected_at DESC"
            params = (artist_id, platform)
        else:
            query = "SELECT * FROM artist_stats WHERE artist_id = %s ORDER BY collected_at DESC"
            params = (artist_id,)
        
        result = self.execute_query(query, params)
        return result if result else []
    
    def get_comprehensive_artist_data(self, artist_id: str) -> Optional[Dict[str, Any]]:
        """Get comprehensive artist data from the view"""
        query = "SELECT * FROM artist_comprehensive_view WHERE id = %s"
        result = self.execute_query(query, (artist_id,))
        return result[0] if result else None
    
    def create_database_tables(self) -> bool:
        """Create all database tables from the SQL script"""
        try:
            # Read the SQL script
            sql_file_path = os.path.join(os.path.dirname(__file__), 'create_database_tables.sql')
            
            if not os.path.exists(sql_file_path):
                logger.error(f"❌ SQL file not found: {sql_file_path}")
                return False
            
            with open(sql_file_path, 'r') as f:
                sql_script = f.read()
            
            # Split into individual statements
            statements = [stmt.strip() for stmt in sql_script.split(';') if stmt.strip()]
            
            # Execute each statement
            for statement in statements:
                if statement and not statement.startswith('--') and not statement.startswith('print'):
                    try:
                        self.execute_query(statement)
                        logger.info(f"✅ Executed: {statement[:50]}...")
                    except Exception as e:
                        logger.warning(f"⚠️ Statement failed: {statement[:50]}... Error: {e}")
                        continue
            
            logger.info("✅ Database tables creation completed")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to create database tables: {e}")
            return False

# Example usage
if __name__ == "__main__":
    # Test the connection
    db = SupabaseDirectConnection()
    
    try:
        # Test connection
        if db.connect():
            print("✅ Database connection successful!")
            
            # Test creating tables
            print("🔨 Creating database tables...")
            if db.create_database_tables():
                print("✅ Tables created successfully!")
            else:
                print("❌ Failed to create tables")
            
            # Test a simple query
            result = db.execute_query("SELECT version()")
            if result:
                print(f"✅ Database version: {result[0]['version']}")
            
        else:
            print("❌ Database connection failed!")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    
    finally:
        db.disconnect()
        print("🔌 Connection closed")
