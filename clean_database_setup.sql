-- Clean Database Setup for IK Music Platform
-- This script creates all tables in the correct order

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create custom types
DO $$ BEGIN
    CREATE TYPE album_type AS ENUM ('album', 'single', 'compilation', 'ep');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE release_status AS ENUM ('official', 'promotional', 'bootleg', 'pseudo-release');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE artist_type AS ENUM ('Person', 'Group', 'Orchestra', 'Choir', 'Character');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE relationship_type AS ENUM ('member_of', 'collaborates_with', 'influenced_by', 'founded_by');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

-- Create tables in dependency order
CREATE TABLE IF NOT EXISTS artists (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    spotify_id VARCHAR(255) UNIQUE,
    musicbrainz_id VARCHAR(255) UNIQUE,
    artist_type artist_type DEFAULT 'Person',
    country VARCHAR(100),
    formed_year INTEGER,
    genres TEXT[],
    image_url TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS artist_stats (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    artist_id UUID REFERENCES artists(id) ON DELETE CASCADE,
    platform VARCHAR(50) NOT NULL,
    followers_count BIGINT,
    popularity_score INTEGER,
    monthly_listeners BIGINT,
    total_plays BIGINT,
    collected_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(artist_id, platform, collected_at)
);

CREATE TABLE IF NOT EXISTS tracks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    artist_id UUID REFERENCES artists(id) ON DELETE CASCADE,
    spotify_id VARCHAR(255) UNIQUE,
    musicbrainz_id VARCHAR(255) UNIQUE,
    name VARCHAR(255) NOT NULL,
    album_name VARCHAR(255),
    duration_ms INTEGER,
    popularity INTEGER,
    genres TEXT[],
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS track_stats (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    track_id UUID REFERENCES tracks(id) ON DELETE CASCADE,
    platform VARCHAR(50) NOT NULL,
    play_count BIGINT,
    stream_count BIGINT,
    collected_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(track_id, platform, collected_at)
);

CREATE TABLE IF NOT EXISTS albums (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    artist_id UUID REFERENCES artists(id) ON DELETE CASCADE,
    spotify_id VARCHAR(255) UNIQUE,
    musicbrainz_id VARCHAR(255) UNIQUE,
    name VARCHAR(255) NOT NULL,
    album_type album_type DEFAULT 'album',
    release_date DATE,
    total_tracks INTEGER,
    popularity INTEGER,
    genres TEXT[],
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS youtube_videos (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    artist_id UUID REFERENCES artists(id) ON DELETE CASCADE,
    video_id VARCHAR(255) UNIQUE NOT NULL,
    title VARCHAR(500) NOT NULL,
    description TEXT,
    view_count BIGINT,
    like_count BIGINT,
    comment_count BIGINT,
    published_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS musicbrainz_artist_data (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    artist_id UUID REFERENCES artists(id) ON DELETE CASCADE,
    musicbrainz_id VARCHAR(255) UNIQUE NOT NULL,
    gender VARCHAR(50),
    begin_date DATE,
    end_date DATE,
    tags TEXT[],
    disambiguation TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS musicbrainz_releases (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    artist_id UUID REFERENCES artists(id) ON DELETE CASCADE,
    musicbrainz_id VARCHAR(255) UNIQUE NOT NULL,
    title VARCHAR(500) NOT NULL,
    release_date DATE,
    release_status release_status DEFAULT 'official',
    album_type album_type DEFAULT 'album',
    country VARCHAR(100),
    tags TEXT[],
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS musicbrainz_recordings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    artist_id UUID REFERENCES artists(id) ON DELETE CASCADE,
    release_id UUID REFERENCES musicbrainz_releases(id) ON DELETE CASCADE,
    musicbrainz_id VARCHAR(255) UNIQUE NOT NULL,
    title VARCHAR(500) NOT NULL,
    length INTEGER,
    tags TEXT[],
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS artist_relationships (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    artist_id UUID REFERENCES artists(id) ON DELETE CASCADE,
    related_artist_id UUID REFERENCES artists(id) ON DELETE CASCADE,
    relationship_type relationship_type NOT NULL,
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS artist_news (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    artist_id UUID REFERENCES artists(id) ON DELETE CASCADE,
    title VARCHAR(500) NOT NULL,
    content TEXT,
    source_url TEXT,
    published_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS fantasy_leagues (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    max_teams INTEGER DEFAULT 10,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS fantasy_teams (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    league_id UUID REFERENCES fantasy_leagues(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    owner_name VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS team_artists (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    team_id UUID REFERENCES fantasy_teams(id) ON DELETE CASCADE,
    artist_id UUID REFERENCES artists(id) ON DELETE CASCADE,
    draft_position INTEGER,
    draft_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(team_id, artist_id)
);

CREATE TABLE IF NOT EXISTS team_performance (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    team_id UUID REFERENCES fantasy_teams(id) ON DELETE CASCADE,
    artist_id UUID REFERENCES artists(id) ON DELETE CASCADE,
    performance_date DATE NOT NULL,
    spotify_score DECIMAL(10,2),
    youtube_score DECIMAL(10,2),
    social_score DECIMAL(10,2),
    total_score DECIMAL(10,2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(team_id, artist_id, performance_date)
);

CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS user_preferences (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    preference_key VARCHAR(100) NOT NULL,
    preference_value TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(user_id, preference_key)
);

-- Create the comprehensive view
CREATE OR REPLACE VIEW artist_comprehensive_view AS
SELECT 
    a.id,
    a.name,
    a.spotify_id,
    a.musicbrainz_id,
    a.artist_type,
    a.country,
    a.formed_year,
    a.genres,
    a.image_url,
    -- Spotify stats
    MAX(CASE WHEN ast.platform = 'spotify' THEN ast.followers_count END) as spotify_followers,
    MAX(CASE WHEN ast.platform = 'spotify' THEN ast.popularity_score END) as spotify_popularity,
    -- YouTube stats
    MAX(CASE WHEN ast.platform = 'youtube' THEN ast.followers_count END) as youtube_subscribers,
    COUNT(DISTINCT yv.id) as youtube_video_count,
    -- MusicBrainz data
    COUNT(DISTINCT mbr.id) as musicbrainz_release_count,
    COUNT(DISTINCT mbrc.id) as musicbrainz_recording_count,
    -- Last updated
    MAX(ast.collected_at) as last_stats_update,
    a.created_at,
    a.updated_at
FROM artists a
LEFT JOIN artist_stats ast ON a.id = ast.artist_id
LEFT JOIN youtube_videos yv ON a.id = yv.artist_id
LEFT JOIN musicbrainz_releases mbr ON a.id = mbr.artist_id
LEFT JOIN musicbrainz_recordings mbrc ON a.id = mbrc.artist_id
GROUP BY a.id, a.name, a.spotify_id, a.musicbrainz_id, a.artist_type, a.country, a.formed_year, a.genres, a.image_url, a.created_at, a.updated_at;

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_artists_spotify_id ON artists(spotify_id);
CREATE INDEX IF NOT EXISTS idx_artists_musicbrainz_id ON artists(musicbrainz_id);
CREATE INDEX IF NOT EXISTS idx_artist_stats_artist_platform ON artist_stats(artist_id, platform);
CREATE INDEX IF NOT EXISTS idx_artist_stats_collected_at ON artist_stats(collected_at);
CREATE INDEX IF NOT EXISTS idx_tracks_artist_id ON tracks(artist_id);
CREATE INDEX IF NOT EXISTS idx_albums_artist_id ON albums(artist_id);
CREATE INDEX IF NOT EXISTS idx_youtube_videos_artist_id ON youtube_videos(artist_id);
CREATE INDEX IF NOT EXISTS idx_musicbrainz_artist_data_artist_id ON musicbrainz_artist_data(artist_id);
CREATE INDEX IF NOT EXISTS idx_artist_relationships_artist_id ON artist_relationships(artist_id);
CREATE INDEX IF NOT EXISTS idx_artist_news_artist_id ON artist_news(artist_id);
CREATE INDEX IF NOT EXISTS idx_fantasy_teams_league_id ON fantasy_teams(league_id);
CREATE INDEX IF NOT EXISTS idx_team_artists_team_id ON team_artists(team_id);
CREATE INDEX IF NOT EXISTS idx_team_performance_team_artist_date ON team_performance(team_id, artist_id, performance_date);

-- Create function for auto-updating timestamps
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for auto-updating timestamps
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

-- Add table comments
COMMENT ON TABLE artists IS 'Core artist information linking all platforms';
COMMENT ON TABLE artist_stats IS 'Real-time statistics from various platforms';
COMMENT ON TABLE tracks IS 'Individual song recordings';
COMMENT ON TABLE albums IS 'Music releases and albums';
COMMENT ON TABLE musicbrainz_artist_data IS 'Rich metadata from MusicBrainz';
COMMENT ON TABLE fantasy_leagues IS 'Fantasy music competition leagues';
COMMENT ON TABLE team_artists IS 'Artists drafted by fantasy teams';
