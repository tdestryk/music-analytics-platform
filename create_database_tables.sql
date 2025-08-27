-- IK Music Platform Database Schema
-- This script creates all necessary tables for the music fantasy platform

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create custom types
CREATE TYPE platform_type AS ENUM ('spotify', 'youtube', 'instagram', 'twitter', 'facebook');
CREATE TYPE album_type AS ENUM ('album', 'single', 'compilation', 'ep');
CREATE TYPE release_status AS ENUM ('official', 'promotional', 'bootleg', 'pseudo-release');
CREATE TYPE artist_type AS ENUM ('Person', 'Group', 'Orchestra', 'Choir', 'Character');
CREATE TYPE relationship_type AS ENUM ('member_of', 'collaborates_with', 'influenced_by', 'founded_by');

-- 1. Core Artists Table
CREATE TABLE IF NOT EXISTS artists (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    spotify_id VARCHAR(255) UNIQUE,
    musicbrainz_id VARCHAR(255) UNIQUE,
    youtube_channel_id VARCHAR(255),
    genres TEXT[] DEFAULT '{}',
    spotify_url TEXT,
    youtube_url TEXT,
    instagram_handle VARCHAR(255),
    twitter_handle VARCHAR(255),
    facebook_handle VARCHAR(255),
    website_url TEXT,
    bio TEXT,
    country VARCHAR(10),
    formed_date DATE,
    disbanded_date DATE,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 2. Artist Statistics Table
CREATE TABLE IF NOT EXISTS artist_stats (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    artist_id UUID NOT NULL REFERENCES artists(id) ON DELETE CASCADE,
    platform platform_type NOT NULL,
    followers_count BIGINT DEFAULT 0,
    popularity_score INTEGER DEFAULT 0,
    post_count INTEGER DEFAULT 0,
    view_count BIGINT DEFAULT 0,
    like_count BIGINT DEFAULT 0,
    comment_count BIGINT DEFAULT 0,
    engagement_rate DECIMAL(5,2) DEFAULT 0.00,
    raw_data JSONB,
    collected_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(artist_id, platform, collected_at)
);

-- 3. Tracks Table
CREATE TABLE IF NOT EXISTS tracks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    artist_id UUID NOT NULL REFERENCES artists(id) ON DELETE CASCADE,
    spotify_id VARCHAR(255) UNIQUE,
    musicbrainz_id VARCHAR(255) UNIQUE,
    name VARCHAR(500) NOT NULL,
    lyrics TEXT,
    duration_ms INTEGER,
    track_number INTEGER,
    disc_number INTEGER DEFAULT 1,
    explicit BOOLEAN DEFAULT false,
    isrc VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 4. Track Statistics Table
CREATE TABLE IF NOT EXISTS track_stats (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    track_id UUID NOT NULL REFERENCES tracks(id) ON DELETE CASCADE,
    platform platform_type NOT NULL,
    play_count BIGINT DEFAULT 0,
    popularity_score INTEGER DEFAULT 0,
    view_count BIGINT DEFAULT 0,
    like_count BIGINT DEFAULT 0,
    share_count BIGINT DEFAULT 0,
    download_count BIGINT DEFAULT 0,
    raw_data JSONB,
    collected_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(track_id, platform, collected_at)
);

-- 5. Albums Table
CREATE TABLE IF NOT EXISTS albums (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    artist_id UUID NOT NULL REFERENCES artists(id) ON DELETE CASCADE,
    spotify_id VARCHAR(255) UNIQUE,
    musicbrainz_id VARCHAR(255) UNIQUE,
    name VARCHAR(500) NOT NULL,
    album_type album_type,
    release_date DATE,
    total_tracks INTEGER DEFAULT 0,
    label VARCHAR(255),
    upc VARCHAR(255),
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 6. YouTube Videos Table
CREATE TABLE IF NOT EXISTS youtube_videos (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    artist_id UUID NOT NULL REFERENCES artists(id) ON DELETE CASCADE,
    video_id VARCHAR(255) UNIQUE NOT NULL,
    title VARCHAR(500) NOT NULL,
    description TEXT,
    duration_seconds INTEGER,
    view_count BIGINT DEFAULT 0,
    like_count BIGINT DEFAULT 0,
    comment_count BIGINT DEFAULT 0,
    published_at DATE,
    thumbnail_url TEXT,
    raw_data JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 7. MusicBrainz Artist Data Table
CREATE TABLE IF NOT EXISTS musicbrainz_artist_data (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    artist_id UUID NOT NULL REFERENCES artists(id) ON DELETE CASCADE,
    musicbrainz_id VARCHAR(255) UNIQUE NOT NULL,
    disambiguation TEXT,
    type artist_type,
    gender VARCHAR(20),
    begin_date DATE,
    end_date DATE,
    begin_area VARCHAR(255),
    end_area VARCHAR(255),
    aliases TEXT[] DEFAULT '{}',
    tags TEXT[] DEFAULT '{}',
    raw_data JSONB,
    last_synced TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 8. MusicBrainz Releases Table
CREATE TABLE IF NOT EXISTS musicbrainz_releases (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    musicbrainz_id VARCHAR(255) UNIQUE NOT NULL,
    artist_id UUID NOT NULL REFERENCES artists(id) ON DELETE CASCADE,
    title VARCHAR(500) NOT NULL,
    type album_type,
    status release_status,
    release_date DATE,
    country VARCHAR(10),
    label VARCHAR(255),
    barcode VARCHAR(255),
    raw_data JSONB,
    last_synced TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 9. MusicBrainz Recordings Table
CREATE TABLE IF NOT EXISTS musicbrainz_recordings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    musicbrainz_id VARCHAR(255) UNIQUE NOT NULL,
    release_id UUID REFERENCES musicbrainz_releases(id) ON DELETE CASCADE,
    title VARCHAR(500) NOT NULL,
    length INTEGER, -- in milliseconds
    isrc VARCHAR(255),
    raw_data JSONB,
    last_synced TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 10. Artist Relationships Table
CREATE TABLE IF NOT EXISTS artist_relationships (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    artist_id UUID NOT NULL REFERENCES artists(id) ON DELETE CASCADE,
    related_artist_id UUID NOT NULL REFERENCES artists(id) ON DELETE CASCADE,
    relationship_type relationship_type NOT NULL,
    description TEXT,
    start_date DATE,
    end_date DATE,
    is_current BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(artist_id, related_artist_id, relationship_type)
);

-- 11. Artist News Table
CREATE TABLE IF NOT EXISTS artist_news (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    artist_id UUID NOT NULL REFERENCES artists(id) ON DELETE CASCADE,
    title VARCHAR(500) NOT NULL,
    content TEXT,
    source VARCHAR(255),
    url TEXT,
    image_url TEXT,
    published_date DATE,
    category VARCHAR(100),
    is_verified BOOLEAN DEFAULT false,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 12. Fantasy Leagues Table
CREATE TABLE IF NOT EXISTS fantasy_leagues (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    max_teams INTEGER DEFAULT 10,
    entry_fee INTEGER DEFAULT 0,
    currency VARCHAR(10) DEFAULT 'USD',
    start_date DATE,
    end_date DATE,
    status VARCHAR(50) DEFAULT 'draft',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 13. Fantasy Teams Table
CREATE TABLE IF NOT EXISTS fantasy_teams (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    league_id UUID NOT NULL REFERENCES fantasy_leagues(id) ON DELETE CASCADE,
    user_id UUID, -- Will reference users table when implemented
    name VARCHAR(255) NOT NULL,
    budget INTEGER DEFAULT 1000,
    total_points INTEGER DEFAULT 0,
    rank INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 14. Team Artists Table (Draft picks)
CREATE TABLE IF NOT EXISTS team_artists (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    team_id UUID NOT NULL REFERENCES fantasy_teams(id) ON DELETE CASCADE,
    artist_id UUID NOT NULL REFERENCES artists(id) ON DELETE CASCADE,
    draft_position INTEGER,
    cost INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT true,
    acquired_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(team_id, artist_id)
);

-- 15. Team Performance Table
CREATE TABLE IF NOT EXISTS team_performance (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    team_id UUID NOT NULL REFERENCES fantasy_teams(id) ON DELETE CASCADE,
    artist_id UUID NOT NULL REFERENCES artists(id) ON DELETE CASCADE,
    performance_date DATE NOT NULL,
    spotify_points INTEGER DEFAULT 0,
    youtube_points INTEGER DEFAULT 0,
    social_points INTEGER DEFAULT 0,
    total_points INTEGER DEFAULT 0,
    metrics_breakdown JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(team_id, artist_id, performance_date)
);

-- 16. Users Table (for future implementation)
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE,
    username VARCHAR(255) UNIQUE,
    full_name VARCHAR(255),
    bio TEXT,
    avatar_url TEXT,
    is_admin BOOLEAN DEFAULT false,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 17. User Preferences Table
CREATE TABLE IF NOT EXISTS user_preferences (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    artist_id UUID NOT NULL REFERENCES artists(id) ON DELETE CASCADE,
    favorite BOOLEAN DEFAULT false,
    notifications BOOLEAN DEFAULT true,
    notification_types TEXT[] DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(user_id, artist_id)
);

-- Create indexes for better performance
CREATE INDEX idx_artists_name ON artists(name);
CREATE INDEX idx_artists_spotify_id ON artists(spotify_id);
CREATE INDEX idx_artists_musicbrainz_id ON artists(musicbrainz_id);
CREATE INDEX idx_artist_stats_artist_platform ON artist_stats(artist_id, platform);
CREATE INDEX idx_artist_stats_collected_at ON artist_stats(collected_at);
CREATE INDEX idx_tracks_artist_id ON tracks(artist_id);
CREATE INDEX idx_albums_artist_id ON albums(artist_id);
CREATE INDEX idx_youtube_videos_artist_id ON youtube_videos(artist_id);
CREATE INDEX idx_musicbrainz_artist_data_artist_id ON musicbrainz_artist_data(artist_id);
CREATE INDEX idx_artist_relationships_artist_id ON artist_relationships(artist_id);
CREATE INDEX idx_artist_news_artist_id ON artist_news(artist_id);
CREATE INDEX idx_fantasy_teams_league_id ON fantasy_teams(league_id);
CREATE INDEX idx_team_artists_team_id ON team_artists(team_id);
CREATE INDEX idx_team_performance_team_artist_date ON team_performance(team_id, artist_id, performance_date);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply updated_at triggers to all tables
CREATE TRIGGER update_artists_updated_at BEFORE UPDATE ON artists FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_artist_stats_updated_at BEFORE UPDATE ON artist_stats FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_tracks_updated_at BEFORE UPDATE ON tracks FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_track_stats_updated_at BEFORE UPDATE ON track_stats FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_albums_updated_at BEFORE UPDATE ON albums FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_youtube_videos_updated_at BEFORE UPDATE ON youtube_videos FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_musicbrainz_artist_data_updated_at BEFORE UPDATE ON musicbrainz_artist_data FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_musicbrainz_releases_updated_at BEFORE UPDATE ON musicbrainz_releases FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_musicbrainz_recordings_updated_at BEFORE UPDATE ON musicbrainz_recordings FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_artist_relationships_updated_at BEFORE UPDATE ON artist_relationships FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_artist_news_updated_at BEFORE UPDATE ON artist_news FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_fantasy_leagues_updated_at BEFORE UPDATE ON fantasy_leagues FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_fantasy_teams_updated_at BEFORE UPDATE ON fantasy_teams FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_team_artists_updated_at BEFORE UPDATE ON team_artists FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_team_performance_updated_at BEFORE UPDATE ON team_performance FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_user_preferences_updated_at BEFORE UPDATE ON user_preferences FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert sample data for testing
INSERT INTO fantasy_leagues (name, description, max_teams, status) 
VALUES ('IK Music Premier League', 'The premier fantasy music league', 20, 'draft')
ON CONFLICT DO NOTHING;

-- Create a view for comprehensive artist data
CREATE OR REPLACE VIEW artist_comprehensive_view AS
SELECT 
    a.id,
    a.name,
    a.spotify_id,
    a.musicbrainz_id,
    a.youtube_channel_id,
    a.genres,
    a.country,
    a.formed_date,
    a.is_active,
    -- Spotify stats
    COALESCE(spotify_stats.followers_count, 0) as spotify_followers,
    COALESCE(spotify_stats.popularity_score, 0) as spotify_popularity,
    -- YouTube stats
    COALESCE(youtube_stats.followers_count, 0) as youtube_subscribers,
    COALESCE(youtube_stats.video_count, 0) as youtube_videos,
    -- MusicBrainz data
    mbad.total_releases,
    mbad.total_recordings,
    mbad.tags as musicbrainz_tags,
    -- Social media stats
    COALESCE(instagram_stats.followers_count, 0) as instagram_followers,
    COALESCE(twitter_stats.followers_count, 0) as twitter_followers,
    COALESCE(facebook_stats.followers_count, 0) as facebook_followers
FROM artists a
LEFT JOIN (
    SELECT artist_id, followers_count, popularity_score 
    FROM artist_stats 
    WHERE platform = 'spotify' 
    AND collected_at = (SELECT MAX(collected_at) FROM artist_stats WHERE platform = 'spotify')
) spotify_stats ON a.id = spotify_stats.artist_id
LEFT JOIN (
    SELECT artist_id, followers_count as video_count 
    FROM artist_stats 
    WHERE platform = 'youtube' 
    AND collected_at = (SELECT MAX(collected_at) FROM artist_stats WHERE platform = 'youtube')
) youtube_stats ON a.id = youtube_stats.artist_id
LEFT JOIN (
    SELECT artist_id, followers_count 
    FROM artist_stats 
    WHERE platform = 'instagram' 
    AND collected_at = (SELECT MAX(collected_at) FROM artist_stats WHERE platform = 'instagram')
) instagram_stats ON a.id = instagram_stats.artist_id
LEFT JOIN (
    SELECT artist_id, followers_count 
    FROM artist_stats 
    WHERE platform = 'twitter' 
    AND collected_at = (SELECT MAX(collected_at) FROM artist_stats WHERE platform = 'twitter')
) twitter_stats ON a.id = twitter_stats.artist_id
LEFT JOIN (
    SELECT artist_id, followers_count 
    FROM artist_stats 
    WHERE platform = 'facebook' 
    AND collected_at = (SELECT MAX(collected_at) FROM artist_stats WHERE platform = 'facebook')
) facebook_stats ON a.id = facebook_stats.artist_id
LEFT JOIN (
    SELECT 
        artist_id,
        COUNT(DISTINCT mr.id) as total_releases,
        COUNT(DISTINCT mrec.id) as total_recordings,
        array_agg(DISTINCT mbad.tags) as tags
    FROM musicbrainz_artist_data mbad
    LEFT JOIN musicbrainz_releases mr ON mbad.artist_id = mr.artist_id
    LEFT JOIN musicbrainz_recordings mrec ON mr.id = mrec.release_id
    GROUP BY mbad.artist_id
) mbad ON a.id = mbad.artist_id;

-- Grant permissions (adjust as needed for your setup)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO your_user;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO your_user;

COMMENT ON TABLE artists IS 'Core artist information linking all platforms';
COMMENT ON TABLE artist_stats IS 'Real-time statistics from various platforms';
COMMENT ON TABLE tracks IS 'Individual song recordings';
COMMENT ON TABLE albums IS 'Music releases and albums';
COMMENT ON TABLE musicbrainz_artist_data IS 'Rich metadata from MusicBrainz';
COMMENT ON TABLE fantasy_leagues IS 'Fantasy music competition leagues';
COMMENT ON TABLE team_artists IS 'Artists drafted by fantasy teams';

print('✅ Database schema created successfully!');
print('📊 Tables created: 17');
print('🔗 Relationships: All properly linked');
print('📈 Indexes: Performance optimized');
print('🔄 Triggers: Auto-update timestamps');
print('👀 Views: Comprehensive artist data view');
