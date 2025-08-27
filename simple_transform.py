#!/usr/bin/env python3
"""
Simple Data Transformation for Original 26 Artists
"""

import pandas as pd
from supabase_direct import SupabaseDirectConnection

def simple_transform():
    """Run a simple transformation to create an enhanced view"""
    print("🎵 Simple Data Transformation for Original 26 Artists")
    print("=" * 60)
    
    try:
        # Connect to database
        db = SupabaseDirectConnection()
        db.connect()
        print("✅ Database connected")
        
        # Get comprehensive artist data with stats and Last.fm info
        query = """
        SELECT 
            a.id,
            a.name,
            a.spotify_id,
            a.genres,
            a.image_url,
            
            -- Spotify stats
            MAX(CASE WHEN s.platform = 'spotify' THEN s.followers_count END) as spotify_followers,
            MAX(CASE WHEN s.platform = 'spotify' THEN s.popularity_score END) as spotify_popularity,
            
            -- YouTube stats  
            MAX(CASE WHEN s.platform = 'youtube' THEN s.followers_count END) as youtube_subscribers,
            MAX(CASE WHEN s.platform = 'youtube' THEN s.total_plays END) as youtube_views,
            
            -- Last.fm stats
            MAX(CASE WHEN s.platform = 'lastfm' THEN s.total_plays END) as lastfm_plays,
            
            -- Last.fm data
            l.tags as lastfm_tags,
            l.bio_summary as lastfm_bio,
            l.similar_artists as lastfm_similar
            
        FROM artists a
        LEFT JOIN artist_stats s ON a.id = s.artist_id
        LEFT JOIN lastfm_artist_data l ON a.id = l.artist_id
        GROUP BY a.id, a.name, a.spotify_id, a.genres, a.image_url, 
                 l.tags, l.bio_summary, l.similar_artists
        ORDER BY a.name
        """
        
        df = pd.read_sql(query, db.connection)
        print(f"✅ Loaded {len(df)} artists with comprehensive data")
        
        # Calculate derived metrics
        df['total_engagement'] = (
            df['spotify_followers'].fillna(0) + 
            df['youtube_subscribers'].fillna(0) + 
            df['lastfm_plays'].fillna(0)
        )
        
        df['avg_popularity'] = df['spotify_popularity'].fillna(50)
        
        # Genre diversity
        df['genre_count'] = df['genres'].apply(lambda x: len(x) if isinstance(x, list) else 0)
        
        # Tag diversity  
        df['tag_count'] = df['lastfm_tags'].apply(lambda x: len(x) if isinstance(x, list) else 0)
        
        # Overall score
        df['overall_score'] = (
            df['total_engagement'] * 0.4 +
            df['avg_popularity'] * 0.3 +
            df['genre_count'] * 10 * 0.15 +
            df['tag_count'] * 10 * 0.15
        )
        
        # Show summary
        print(f"\n📊 Summary for {len(df)} artists:")
        print(f"   • Total Engagement: {df['total_engagement'].sum():,.0f}")
        print(f"   • Average Popularity: {df['avg_popularity'].mean():.1f}")
        print(f"   • Average Genres per Artist: {df['genre_count'].mean():.1f}")
        print(f"   • Average Tags per Artist: {df['tag_count'].mean():.1f}")
        
        print(f"\n🏆 Top 5 Artists by Overall Score:")
        top_5 = df.nlargest(5, 'overall_score')[['name', 'overall_score', 'total_engagement']]
        for idx, row in top_5.iterrows():
            print(f"   • {row['name']}: {row['overall_score']:,.0f} (Engagement: {row['total_engagement']:,.0f})")
        
        # Save to a simple CSV for analysis
        df.to_csv('artist_analysis.csv', index=False)
        print(f"\n💾 Data saved to artist_analysis.csv")
        
        db.disconnect()
        print("✅ Simple transformation completed!")
        return True
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

if __name__ == "__main__":
    simple_transform()
