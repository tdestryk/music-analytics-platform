# IK Music Database Model

## Overview
This document defines the database schema for the IK Music platform, integrating data from multiple music APIs and services.

## Current API Integrations
- **Spotify API**: Artist profiles, tracks, albums, popularity metrics
- **YouTube Data API v3**: Channel statistics, video counts, subscriber data
- **MusicBrainz**: Open music database for comprehensive artist information

## Database Schema (Mermaid ERD)

```mermaid
erDiagram
    %% Core Artist Information
    artists {
        uuid id PK
        varchar name "Artist name"
        varchar spotify_id "Spotify artist ID"
        varchar musicbrainz_id "MusicBrainz artist ID"
        varchar youtube_channel_id "YouTube channel ID"
        text[] genres "Array of music genres"
        varchar spotify_url "Spotify profile URL"
        varchar youtube_url "YouTube channel URL"
        varchar instagram_handle "Instagram username"
        varchar twitter_handle "Twitter/X username"
        varchar facebook_handle "Facebook page"
        varchar website_url "Official website"
        text bio "Artist biography"
        varchar country "Country of origin"
        date formed_date "When artist/band formed"
        date disbanded_date "When artist/band disbanded"
        boolean is_active "Currently active"
        timestamp created_at "Record creation time"
        timestamp updated_at "Last update time"
    }

    %% Artist Statistics (Real-time data)
    artist_stats {
        uuid id PK
        uuid artist_id FK "References artists.id"
        varchar platform "spotify, youtube, instagram, twitter, facebook"
        bigint followers_count "Follower/subscriber count"
        integer popularity_score "Platform-specific popularity (0-100)"
        integer post_count "Number of posts/videos"
        bigint view_count "Total views/engagement"
        bigint like_count "Total likes/hearts"
        bigint comment_count "Total comments"
        decimal engagement_rate "Engagement percentage"
        json raw_data "Raw API response data"
        timestamp collected_at "When data was collected"
        timestamp created_at "Record creation time"
        timestamp updated_at "Last update time"
    }

    %% Tracks Information
    tracks {
        uuid id PK
        uuid artist_id FK "References artists.id"
        varchar spotify_id "Spotify track ID"
        varchar musicbrainz_id "MusicBrainz recording ID"
        varchar name "Track title"
        text lyrics "Track lyrics (if available)"
        integer duration_ms "Duration in milliseconds"
        integer track_number "Track number on album"
        integer disc_number "Disc number"
        boolean explicit "Explicit content flag"
        varchar isrc "International Standard Recording Code"
        timestamp created_at "Record creation time"
        timestamp updated_at "Last update time"
    }

    %% Track Statistics
    track_stats {
        uuid id PK
        uuid track_id FK "References tracks.id"
        varchar platform "spotify, youtube, apple_music"
        bigint play_count "Number of plays/streams"
        integer popularity_score "Platform popularity (0-100)"
        bigint view_count "YouTube view count"
        bigint like_count "Number of likes"
        bigint share_count "Number of shares"
        bigint download_count "Number of downloads"
        json raw_data "Raw API response data"
        timestamp collected_at "When data was collected"
        timestamp created_at "Record creation time"
        timestamp updated_at "Last update time"
    }

    %% Albums Information
    albums {
        uuid id PK
        uuid artist_id FK "References artists.id"
        varchar spotify_id "Spotify album ID"
        varchar musicbrainz_id "MusicBrainz release ID"
        varchar name "Album title"
        varchar album_type "album, single, compilation, ep"
        date release_date "Release date"
        integer total_tracks "Total number of tracks"
        varchar label "Record label"
        varchar upc "Universal Product Code"
        text description "Album description"
        timestamp created_at "Record creation time"
        timestamp updated_at "Last update time"
    }

    %% YouTube Videos
    youtube_videos {
        uuid id PK
        uuid artist_id FK "References artists.id"
        varchar video_id "YouTube video ID"
        varchar title "Video title"
        text description "Video description"
        integer duration_seconds "Video duration"
        bigint view_count "View count"
        bigint like_count "Like count"
        bigint comment_count "Comment count"
        date published_at "Publication date"
        varchar thumbnail_url "Thumbnail image URL"
        json raw_data "Raw API response data"
        timestamp created_at "Record creation time"
        timestamp updated_at "Last update time"
    }

    %% MusicBrainz Additional Data
    musicbrainz_artist_data {
        uuid id PK
        uuid artist_id FK "References artists.id"
        varchar musicbrainz_id "MusicBrainz artist ID"
        text disambiguation "Artist disambiguation notes"
        varchar type "Person, Group, Orchestra, Choir, Character"
        varchar gender "Male, Female, Other"
        date begin_date "Career start date"
        date end_date "Career end date"
        varchar begin_area "Where career started"
        varchar end_area "Where career ended"
        text[] aliases "Alternative names"
        text[] tags "MusicBrainz tags"
        json raw_data "Raw MusicBrainz API data"
        timestamp last_synced "Last MusicBrainz sync"
        timestamp created_at "Record creation time"
        timestamp updated_at "Last update time"
    }

    %% Artist Relationships
    artist_relationships {
        uuid id PK
        uuid artist_id FK "References artists.id"
        uuid related_artist_id FK "References artists.id"
        varchar relationship_type "member_of, collaborates_with, influenced_by"
        text description "Relationship description"
        date start_date "When relationship started"
        date end_date "When relationship ended"
        boolean is_current "Currently active relationship"
        timestamp created_at "Record creation time"
        timestamp updated_at "Last update time"
    }

    %% News and Updates
    artist_news {
        uuid id PK
        uuid artist_id FK "References artists.id"
        varchar title "News headline"
        text content "News content"
        varchar source "News source"
        varchar url "News article URL"
        varchar image_url "News image URL"
        date published_date "Publication date"
        varchar category "tour, album, award, collaboration"
        boolean is_verified "Verified news source"
        timestamp created_at "Record creation time"
        timestamp updated_at "Last update time"
    }

    %% Fantasy League System
    fantasy_leagues {
        uuid id PK
        varchar name "League name"
        text description "League description"
        integer max_teams "Maximum number of teams"
        integer entry_fee "Entry fee amount"
        varchar currency "Currency code"
        date start_date "League start date"
        date end_date "League end date"
        varchar status "draft, active, completed"
        timestamp created_at "Record creation time"
        timestamp updated_at "Last update time"
    }

    %% Fantasy Teams
    fantasy_teams {
        uuid id PK
        uuid league_id FK "References fantasy_leagues.id"
        uuid user_id FK "References users.id"
        varchar name "Team name"
        integer budget "Team budget"
        integer total_points "Total fantasy points"
        integer rank "Current rank in league"
        timestamp created_at "Record creation time"
        timestamp updated_at "Last update time"
    }

    %% Team Artists (Draft picks)
    team_artists {
        uuid id PK
        uuid team_id FK "References fantasy_teams.id"
        uuid artist_id FK "References artists.id"
        integer draft_position "Draft position"
        integer cost "Artist cost in fantasy points"
        boolean is_active "Currently active on team"
        timestamp acquired_at "When acquired"
        timestamp created_at "Record creation time"
        timestamp updated_at "Last update time"
    }

    %% Performance Tracking
    team_performance {
        uuid id PK
        uuid team_id FK "References fantasy_teams.id"
        uuid artist_id FK "References artists.id"
        date performance_date "Date of performance"
        integer spotify_points "Points from Spotify metrics"
        integer youtube_points "Points from YouTube metrics"
        integer social_points "Points from social media"
        integer total_points "Total points earned"
        json metrics_breakdown "Detailed metrics breakdown"
        timestamp created_at "Record creation time"
        timestamp updated_at "Last update time"
    }

    %% Users and Profiles
    users {
        uuid id PK
        varchar email "User email"
        varchar username "Username"
        varchar full_name "Full name"
        text bio "User biography"
        varchar avatar_url "Profile picture URL"
        boolean is_admin "Admin privileges"
        timestamp created_at "Record creation time"
        timestamp updated_at "Last update time"
    }

    %% User Preferences
    user_preferences {
        uuid id PK
        uuid user_id FK "References users.id"
        uuid artist_id FK "References artists.id"
        boolean favorite "Is favorite artist"
        boolean notifications "Receive notifications"
        varchar[] notification_types "Types of notifications"
        timestamp created_at "Record creation time"
        timestamp updated_at "Last update time"
    }

    %% Relationships
    artists ||--o{ artist_stats : "has"
    artists ||--o{ tracks : "creates"
    artists ||--o{ albums : "releases"
    artists ||--o{ youtube_videos : "uploads"
    artists ||--o{ musicbrainz_artist_data : "has"
    artists ||--o{ artist_relationships : "relates_to"
    artists ||--o{ artist_news : "featured_in"
    artists ||--o{ team_artists : "drafted_by"
    artists ||--o{ user_preferences : "preferred_by"
    
    tracks ||--o{ track_stats : "has"
    albums ||--o{ tracks : "contains"
    
    fantasy_leagues ||--o{ fantasy_teams : "contains"
    fantasy_teams ||--o{ team_artists : "drafts"
    fantasy_teams ||--o{ team_performance : "tracks"
    users ||--o{ fantasy_teams : "owns"
    users ||--o{ user_preferences : "has"
```

## Key Features

### 1. **Real-time Data Integration**
- **Spotify API**: Live follower counts, popularity scores, track analytics
- **YouTube API**: Subscriber counts, video statistics, engagement metrics
- **MusicBrainz**: Comprehensive artist metadata, relationships, discography

### 2. **Fantasy League System**
- **Team Management**: Users can draft artists and manage teams
- **Scoring System**: Points based on real-time artist performance
- **League Competition**: Multiple leagues with rankings and prizes

### 3. **Comprehensive Analytics**
- **Cross-platform Metrics**: Unified view across all platforms
- **Historical Tracking**: Performance trends over time
- **Engagement Analysis**: Social media and streaming metrics

### 4. **Data Freshness**
- **Auto-updates**: Scheduled data collection every 5 minutes
- **API Monitoring**: Health checks and error handling
- **Fallback Data**: Sample data when APIs are unavailable

## MusicBrainz Integration

### **Why MusicBrainz?**
- **Open Source**: Free to use, no API limits
- **Comprehensive**: Covers 1.5+ million artists
- **Legally Safe**: Open database with proper licensing
- **Rich Metadata**: Detailed artist relationships, discography, tags

### **Update Frequency**
- **Real-time Updates**: Community-driven updates
- **Daily Syncs**: Regular data synchronization
- **API Reliability**: 99.9% uptime guarantee
- **Data Quality**: Community-verified information

### **Integration Benefits**
- **Complete Discography**: All releases, singles, collaborations
- **Artist Relationships**: Band members, collaborations, influences
- **Music Tags**: Genre classification, mood, style
- **Geographic Data**: Artist origins, recording locations

## Implementation Notes

### **Database Choice: Supabase (PostgreSQL)**
- **Scalability**: Handles millions of records
- **Real-time**: Built-in real-time subscriptions
- **JSON Support**: Native JSON field support
- **Full-text Search**: Advanced search capabilities

### **Data Collection Strategy**
- **Incremental Updates**: Only update changed records
- **Rate Limiting**: Respect API rate limits
- **Error Handling**: Graceful degradation
- **Data Validation**: Ensure data quality

### **Performance Optimizations**
- **Indexing**: Strategic database indexes
- **Caching**: Redis for frequently accessed data
- **Partitioning**: Time-based table partitioning
- **Archiving**: Historical data archiving strategy

This database model provides a solid foundation for the IK Music platform, integrating multiple data sources while maintaining performance and scalability.
