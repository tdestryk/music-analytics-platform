-- Database Schema for IK Music Fantasy Platform
-- This file contains the SQL commands to create all necessary tables in Supabase

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Artists table - Main artist information
CREATE TABLE IF NOT EXISTS artists (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL UNIQUE,
    spotify_id VARCHAR(255) UNIQUE,
    youtube_channel_id VARCHAR(255),
    genres TEXT[],
    spotify_url TEXT,
    youtube_url TEXT,
    instagram_handle VARCHAR(255),
    twitter_handle VARCHAR(255),
    facebook_handle VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Artist stats table - Historical tracking of artist statistics
CREATE TABLE IF NOT EXISTS artist_stats (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    artist_id UUID REFERENCES artists(id) ON DELETE CASCADE,
    collection_date DATE NOT NULL,
    
    -- Spotify stats
    spotify_followers BIGINT,
    spotify_popularity INTEGER,
    
    -- YouTube stats
    youtube_subscribers BIGINT,
    youtube_video_count INTEGER,
    youtube_view_count BIGINT,
    
    -- Social media stats (when available)
    instagram_followers BIGINT,
    twitter_followers BIGINT,
    facebook_followers BIGINT,
    
    -- Calculated metrics
    total_followers BIGINT,
    engagement_score DECIMAL(5,2),
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- Ensure one record per artist per day
    UNIQUE(artist_id, collection_date)
);

-- Tracks table - Artist's top tracks
CREATE TABLE IF NOT EXISTS tracks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    artist_id UUID REFERENCES artists(id) ON DELETE CASCADE,
    name VARCHAR(500) NOT NULL,
    spotify_id VARCHAR(255),
    spotify_url TEXT,
    popularity INTEGER,
    duration_ms INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Track stats table - Historical tracking of track performance
CREATE TABLE IF NOT EXISTS track_stats (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    track_id UUID REFERENCES tracks(id) ON DELETE CASCADE,
    collection_date DATE NOT NULL,
    popularity INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    UNIQUE(track_id, collection_date)
);

-- Albums table - Artist's albums and singles
CREATE TABLE IF NOT EXISTS albums (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    artist_id UUID REFERENCES artists(id) ON DELETE CASCADE,
    name VARCHAR(500) NOT NULL,
    spotify_id VARCHAR(255),
    spotify_url TEXT,
    album_type VARCHAR(50),
    release_date DATE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- YouTube videos table - Recent videos from artist channels
CREATE TABLE IF NOT EXISTS youtube_videos (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    artist_id UUID REFERENCES artists(id) ON DELETE CASCADE,
    title VARCHAR(500) NOT NULL,
    youtube_id VARCHAR(255) UNIQUE,
    youtube_url TEXT,
    published_at TIMESTAMP WITH TIME ZONE,
    view_count BIGINT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- News table - Artist news and updates
CREATE TABLE IF NOT EXISTS artist_news (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    artist_id UUID REFERENCES artists(id) ON DELETE CASCADE,
    title VARCHAR(500) NOT NULL,
    content TEXT,
    source_url TEXT,
    source_name VARCHAR(255),
    published_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Fantasy league tables
CREATE TABLE IF NOT EXISTS fantasy_leagues (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    max_participants INTEGER DEFAULT 10,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Fantasy teams table
CREATE TABLE IF NOT EXISTS fantasy_teams (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    league_id UUID REFERENCES fantasy_leagues(id) ON DELETE CASCADE,
    user_id UUID, -- Will reference your user system
    team_name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Team artists table - Artists selected by fantasy teams
CREATE TABLE IF NOT EXISTS team_artists (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    team_id UUID REFERENCES fantasy_teams(id) ON DELETE CASCADE,
    artist_id UUID REFERENCES artists(id) ON DELETE CASCADE,
    added_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    UNIQUE(team_id, artist_id)
);

-- Team performance table - Daily/weekly team scores
CREATE TABLE IF NOT EXISTS team_performance (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    team_id UUID REFERENCES fantasy_teams(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    total_score DECIMAL(10,2),
    spotify_score DECIMAL(10,2),
    youtube_score DECIMAL(10,2),
    social_score DECIMAL(10,2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    UNIQUE(team_id, date)
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_artists_name ON artists(name);
CREATE INDEX IF NOT EXISTS idx_artists_spotify_id ON artists(spotify_id);
CREATE INDEX IF NOT EXISTS idx_artist_stats_artist_date ON artist_stats(artist_id, collection_date);
CREATE INDEX IF NOT EXISTS idx_tracks_artist_id ON tracks(artist_id);
CREATE INDEX IF NOT EXISTS idx_albums_artist_id ON albums(artist_id);
CREATE INDEX IF NOT EXISTS idx_youtube_videos_artist_id ON youtube_videos(artist_id);
CREATE INDEX IF NOT EXISTS idx_artist_news_artist_id ON artist_news(artist_id);

-- Create a function to update the updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger for artists table
CREATE TRIGGER update_artists_updated_at 
    BEFORE UPDATE ON artists 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Create a function to calculate total followers
CREATE OR REPLACE FUNCTION calculate_total_followers()
RETURNS TRIGGER AS $$
BEGIN
    NEW.total_followers = COALESCE(NEW.spotify_followers, 0) + 
                          COALESCE(NEW.youtube_subscribers, 0) + 
                          COALESCE(NEW.instagram_followers, 0) + 
                          COALESCE(NEW.twitter_followers, 0) + 
                          COALESCE(NEW.facebook_followers, 0);
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger for artist_stats table
CREATE TRIGGER calculate_total_followers_trigger
    BEFORE INSERT OR UPDATE ON artist_stats
    FOR EACH ROW EXECUTE FUNCTION calculate_total_followers();

-- Create a function to calculate engagement score
CREATE OR REPLACE FUNCTION calculate_engagement_score()
RETURNS TRIGGER AS $$
BEGIN
    -- Simple engagement score based on follower growth and popularity
    NEW.engagement_score = CASE 
        WHEN NEW.total_followers > 0 THEN 
            (COALESCE(NEW.spotify_popularity, 0) * 0.4 + 
             (COALESCE(NEW.youtube_view_count, 0) / GREATEST(NEW.total_followers, 1)) * 0.6)
        ELSE 0 
    END;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger for engagement score
CREATE TRIGGER calculate_engagement_score_trigger
    BEFORE INSERT OR UPDATE ON artist_stats
    FOR EACH ROW EXECUTE FUNCTION calculate_engagement_score();

-- Insert sample data for the 26 artists
INSERT INTO artists (name, spotify_id, genres, instagram_handle, twitter_handle, facebook_handle) VALUES
('Bad Bunny', '4q3ewBCX7sLwd24euuV69X', ARRAY['reggaeton', 'latin', 'trap'], 'badbunnypr', 'sanbenito', 'BadBunnyOfficial'),
('Doja Cat', '5cj0lLjcoR7YOSnhnX0Po5', ARRAY['pop', 'hip hop', 'r&b'], 'dojacat', 'DojaCat', 'DojaCat'),
('Foo Fighters', '7jy3rLJdDQY21OgRLCZ9sD', ARRAY['rock', 'alternative rock', 'grunge'], 'foofighters', 'foofighters', 'foofighters'),
('Garbage', '6mOjTKnQ2Uh8z0s7P3SHPc', ARRAY['alternative rock', 'electronic rock', 'industrial rock'], 'garbage', 'garbage', 'garbage'),
('Ghost', '1Qp56T7n950O3EGMsSl81D', ARRAY['heavy metal', 'hard rock', 'progressive rock'], 'thebandghost', 'thebandghost', 'thebandghost'),
('Green Day', '7oPftvlQ6AkI0aIvk5xM4j', ARRAY['punk rock', 'alternative rock', 'pop punk'], 'greenday', 'GreenDay', 'GreenDay'),
('Kendrick Lamar', '2YZyLoL8N0Wb9xBt1NhZWg', ARRAY['hip hop', 'rap', 'conscious hip hop'], 'kendricklamar', 'kendricklamar', 'kendricklamar'),
('Kings Of Leon', '2qk9voo8llSGYcZ6xrBzKx', ARRAY['rock', 'alternative rock', 'southern rock'], 'kingsofleon', 'kingsofleon', 'kingsofleon'),
('Muse', '12Chz98pHFMPJEknJQMWvI', ARRAY['rock', 'alternative rock', 'progressive rock'], 'muse', 'muse', 'muse'),
('Lola Young', '2PuudnWPtLInYjKcbPBl3B', ARRAY['pop', 'r&b', 'soul'], 'lolayoung', 'lolayoung', 'lolayoung'),
('Spiritbox', '4MzJMcHQBl9SIYSjwWn8QU', ARRAY['metalcore', 'progressive metal', 'alternative metal'], 'spiritboxband', 'spiritboxband', 'spiritboxband'),
('Radiohead', '4Z8W4fKeB5YxbusRsdQVPb', ARRAY['alternative rock', 'art rock', 'experimental rock'], 'radiohead', 'radiohead', 'radiohead'),
('Snoop Dogg', '7hJcb9fa4alzcOq3EaNPoG', ARRAY['hip hop', 'rap', 'gangsta rap'], 'snoopdogg', 'SnoopDogg', 'snoopdogg'),
('The Killers', '0C0XlULifJtAgn6ZNCW2eu', ARRAY['rock', 'alternative rock', 'indie rock'], 'thekillers', 'thekillers', 'thekillers'),
('Smashing Pumpkins', '40Yq4vzPs9VNUrIBG5Jr2f', ARRAY['rock', 'alternative rock', 'grunge'], 'smashingpumpkins', 'smashingpumpkins', 'smashingpumpkins'),
('Volbeat', '0LcJFqbK63uTDaaP47OQDq', ARRAY['heavy metal', 'hard rock', 'rockabilly'], 'volbeat', 'volbeat', 'volbeat'),
('Weezer', '3jOstUTkEu2JkjvRdBA5Gu', ARRAY['rock', 'alternative rock', 'power pop'], 'weezer', 'Weezer', 'weezer'),
('Cannons', '4A0jVqUgN4LbV8t40GrjPQ', ARRAY['indie pop', 'dream pop', 'synthwave'], 'cannons', 'cannons', 'cannons'),
('Conquer Divide', '4ZznAOb4aE3va5Jka1a4Ab', ARRAY['metalcore', 'post-hardcore', 'alternative metal'], 'conquerdivide', 'conquerdivide', 'conquerdivide'),
('Daste.', '2uAw6wWXaJo2Vd7JGLACby', ARRAY['indie pop', 'alternative', 'electronic'], 'daste', 'daste', 'daste'),
('Emotional Oranges', '12trz2INGmxrX3nQhonWpO', ARRAY['r&b', 'soul', 'pop'], 'emotionaloranges', 'emotionaloranges', 'emotionaloranges'),
('Leisure', '7bMxS32ezBYWxB1YQELN4N', ARRAY['indie pop', 'alternative', 'electronic'], 'leisure', 'leisure', 'leisure'),
('Nothing But Thieves', '1k0B9wyoVf9qrMZqcfFMaU', ARRAY['rock', 'alternative rock', 'indie rock'], 'nothingbutthieves', 'nothingbutthieves', 'nothingbutthieves'),
('Thornhill', '2E691W9DIPBcWtV0QEFu5w', ARRAY['metalcore', 'progressive metal', 'alternative metal'], 'thornhillband', 'thornhillband', 'thornhillband'),
('Wet Leg', '2BRd0tMa1fsEgwMBdO2qvg', ARRAY['indie rock', 'post-punk', 'alternative rock'], 'wetlegband', 'wetlegband', 'wetlegband')
ON CONFLICT (name) DO NOTHING;

-- Create views for easy data access
CREATE OR REPLACE VIEW artist_overview AS
SELECT 
    a.id,
    a.name,
    a.genres,
    a.spotify_url,
    a.youtube_url,
    a.instagram_handle,
    a.twitter_handle,
    a.facebook_handle,
    COALESCE(latest_stats.spotify_followers, 0) as current_spotify_followers,
    COALESCE(latest_stats.youtube_subscribers, 0) as current_youtube_subscribers,
    COALESCE(latest_stats.total_followers, 0) as total_followers,
    COALESCE(latest_stats.engagement_score, 0) as engagement_score,
    latest_stats.collection_date as last_updated
FROM artists a
LEFT JOIN LATERAL (
    SELECT * FROM artist_stats 
    WHERE artist_id = a.id 
    ORDER BY collection_date DESC 
    LIMIT 1
) latest_stats ON true;

-- Create view for fantasy league standings
CREATE OR REPLACE VIEW fantasy_standings AS
SELECT 
    fl.name as league_name,
    ft.team_name,
    tp.date,
    tp.total_score,
    tp.spotify_score,
    tp.youtube_score,
    tp.social_score,
    ROW_NUMBER() OVER (PARTITION BY fl.id, tp.date ORDER BY tp.total_score DESC) as rank
FROM fantasy_leagues fl
JOIN fantasy_teams ft ON ft.league_id = fl.id
JOIN team_performance tp ON tp.team_id = ft.id
ORDER BY fl.id, tp.date DESC, tp.total_score DESC;

-- Grant necessary permissions (adjust based on your Supabase setup)
-- GRANT SELECT ON ALL TABLES IN SCHEMA public TO authenticated;
-- GRANT INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO authenticated;
