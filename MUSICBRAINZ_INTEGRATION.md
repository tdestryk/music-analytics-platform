# MusicBrainz Integration Guide

## Overview
MusicBrainz is an open music encyclopedia that provides comprehensive metadata about music artists, releases, and recordings. This document outlines how to integrate MusicBrainz with the IK Music platform.

## Why MusicBrainz?

### **Legal & Licensing**
- ✅ **Completely Free**: No licensing fees or usage limits
- ✅ **Open Source**: Community-driven development
- ✅ **Legal to Use**: Proper licensing for commercial use
- ✅ **No API Keys Required**: Direct HTTP access

### **Data Coverage**
- **1.5+ Million Artists**: Comprehensive coverage
- **10+ Million Releases**: Albums, singles, EPs
- **25+ Million Recordings**: Individual tracks
- **Global Coverage**: International music database

### **Update Frequency**
- **Real-time Updates**: Community contributions
- **Daily Syncs**: Automated data synchronization
- **API Reliability**: 99.9% uptime
- **Data Freshness**: Constantly updated by music experts

## MusicBrainz API

### **Base URL**
```
https://musicbrainz.org/ws/2/
```

### **Rate Limits**
- **No Rate Limiting**: Unlike commercial APIs
- **Respectful Usage**: Recommended 1 request per second
- **User-Agent Required**: Must identify your application

### **Authentication**
- **No API Key Required**: Public access
- **User-Agent Header**: Required for identification
- **Respectful Crawling**: Follow robots.txt guidelines

## API Endpoints

### **1. Artist Search**
```bash
GET /artist/?query=name:"Bad Bunny"&fmt=json
```

**Response Example:**
```json
{
  "artists": [
    {
      "id": "4q3ewBCX7sLwd24euuV69X",
      "name": "Bad Bunny",
      "type": "Person",
      "country": "PR",
      "begin-date": "1994-03-10",
      "genres": [
        {
          "name": "reggaeton"
        }
      ],
      "tags": [
        {
          "name": "latin trap",
          "count": 5
        }
      ]
    }
  ]
}
```

### **2. Artist Details**
```bash
GET /artist/4q3ewBCX7sLwd24euuV69X?fmt=json&inc=releases+recordings+relationships
```

**Response Includes:**
- Basic artist information
- All releases (albums, singles)
- Recordings (tracks)
- Artist relationships
- Collaborations
- Band memberships

### **3. Release Information**
```bash
GET /release/12345678-1234-1234-1234-123456789012?fmt=json&inc=recordings+artists
```

**Response Includes:**
- Release details
- Track listings
- Artist credits
- Release dates
- Record labels

## Implementation Strategy

### **1. Data Collection**
```python
import requests
import time
from typing import Dict, List, Optional

class MusicBrainzCollector:
    def __init__(self):
        self.base_url = "https://musicbrainz.org/ws/2"
        self.headers = {
            "User-Agent": "IKMusic/1.0.0 (your-email@domain.com)"
        }
    
    def search_artist(self, name: str) -> Optional[Dict]:
        """Search for artist by name"""
        url = f"{self.base_url}/artist/"
        params = {
            "query": f'name:"{name}"',
            "fmt": "json"
        }
        
        try:
            response = requests.get(url, params=params, headers=self.headers)
            response.raise_for_status()
            
            data = response.json()
            if data.get("artists"):
                return data["artists"][0]
            
            return None
            
        except requests.RequestException as e:
            print(f"Error searching for artist {name}: {e}")
            return None
    
    def get_artist_details(self, artist_id: str) -> Optional[Dict]:
        """Get comprehensive artist details"""
        url = f"{self.base_url}/artist/{artist_id}"
        params = {
            "fmt": "json",
            "inc": "releases+recordings+relationships+tags+genres"
        }
        
        try:
            response = requests.get(url, params=params, headers=self.headers)
            response.raise_for_status()
            
            return response.json()
            
        except requests.RequestException as e:
            print(f"Error getting artist details for {artist_id}: {e}")
            return None
    
    def get_release_details(self, release_id: str) -> Optional[Dict]:
        """Get release details with tracks"""
        url = f"{self.base_url}/release/{release_id}"
        params = {
            "fmt": "json",
            "inc": "recordings+artists+labels"
        }
        
        try:
            response = requests.get(url, params=params, headers=self.headers)
            response.raise_for_status()
            
            return response.json()
            
        except requests.RequestException as e:
            print(f"Error getting release details for {release_id}: {e}")
            return None
```

### **2. Data Synchronization**
```python
class MusicBrainzSync:
    def __init__(self, db_connection):
        self.db = db_connection
        self.collector = MusicBrainzCollector()
    
    def sync_artist(self, artist_name: str) -> bool:
        """Sync artist data from MusicBrainz"""
        try:
            # Search for artist
            artist_data = self.collector.search_artist(artist_name)
            if not artist_data:
                return False
            
            # Get detailed information
            details = self.collector.get_artist_details(artist_data["id"])
            if not details:
                return False
            
            # Update database
            self.update_artist_in_db(details)
            
            # Sync releases
            self.sync_artist_releases(details)
            
            # Sync relationships
            self.sync_artist_relationships(details)
            
            return True
            
        except Exception as e:
            print(f"Error syncing artist {artist_name}: {e}")
            return False
    
    def sync_artist_releases(self, artist_data: Dict):
        """Sync all releases for an artist"""
        releases = artist_data.get("releases", [])
        
        for release in releases:
            try:
                # Get detailed release info
                release_details = self.collector.get_release_details(release["id"])
                if release_details:
                    self.update_release_in_db(release_details)
                    
                # Respect rate limiting
                time.sleep(1)
                
            except Exception as e:
                print(f"Error syncing release {release['id']}: {e}")
                continue
```

### **3. Database Integration**
```sql
-- Create MusicBrainz-specific tables
CREATE TABLE IF NOT EXISTS musicbrainz_artists (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    musicbrainz_id VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    type VARCHAR(50),
    gender VARCHAR(20),
    country VARCHAR(10),
    begin_date DATE,
    end_date DATE,
    begin_area VARCHAR(255),
    end_area VARCHAR(255),
    aliases TEXT[],
    tags TEXT[],
    raw_data JSONB,
    last_synced TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS musicbrainz_releases (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    musicbrainz_id VARCHAR(255) UNIQUE NOT NULL,
    artist_id UUID REFERENCES artists(id),
    title VARCHAR(500) NOT NULL,
    type VARCHAR(50),
    status VARCHAR(50),
    release_date DATE,
    country VARCHAR(10),
    label VARCHAR(255),
    barcode VARCHAR(255),
    raw_data JSONB,
    last_synced TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS musicbrainz_recordings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    musicbrainz_id VARCHAR(255) UNIQUE NOT NULL,
    release_id UUID REFERENCES musicbrainz_releases(id),
    title VARCHAR(500) NOT NULL,
    length INTEGER, -- in milliseconds
    isrc VARCHAR(255),
    raw_data JSONB,
    last_synced TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

## Update Frequency & Data Freshness

### **Real-time Updates**
- **Community Contributions**: Music experts update data constantly
- **Release Information**: New releases added within days
- **Artist Changes**: Lineup changes, new collaborations
- **Genre Evolution**: New music styles and classifications

### **Synchronization Strategy**
```python
class DataSyncScheduler:
    def __init__(self):
        self.sync_intervals = {
            "artists": 24 * 60 * 60,  # Daily
            "releases": 6 * 60 * 60,   # Every 6 hours
            "recordings": 12 * 60 * 60, # Every 12 hours
            "relationships": 24 * 60 * 60 # Daily
        }
    
    def schedule_syncs(self):
        """Schedule regular data synchronization"""
        import schedule
        import time
        
        # Daily artist sync
        schedule.every().day.at("02:00").do(self.sync_all_artists)
        
        # Every 6 hours release sync
        schedule.every(6).hours.do(self.sync_new_releases)
        
        # Every 12 hours recording sync
        schedule.every(12).hours.do(self.sync_new_recordings)
        
        # Run scheduler
        while True:
            schedule.run_pending()
            time.sleep(60)
    
    def sync_all_artists(self):
        """Sync all artists in database"""
        artists = self.db.get_all_artists()
        
        for artist in artists:
            try:
                self.musicbrainz_sync.sync_artist(artist["name"])
                time.sleep(1)  # Respect rate limiting
            except Exception as e:
                print(f"Error syncing artist {artist['name']}: {e}")
                continue
```

## Benefits for IK Music Platform

### **1. Comprehensive Artist Data**
- **Complete Discography**: All releases, singles, collaborations
- **Artist Relationships**: Band members, collaborations, influences
- **Music Tags**: Genre classification, mood, style
- **Geographic Data**: Artist origins, recording locations

### **2. Fantasy League Enhancement**
- **Historical Performance**: Track artist success over time
- **Collaboration Networks**: Identify related artists for drafting
- **Genre Analysis**: Understand artist evolution and trends
- **Release Cycles**: Predict when artists might release new music

### **3. User Experience**
- **Rich Artist Profiles**: Comprehensive artist information
- **Music Discovery**: Find related artists and releases
- **Timeline Views**: Artist career progression
- **Relationship Maps**: Visual artist collaboration networks

## Implementation Timeline

### **Phase 1: Basic Integration (Week 1-2)**
- Set up MusicBrainz API client
- Implement basic artist search
- Create database tables
- Basic data synchronization

### **Phase 2: Enhanced Data (Week 3-4)**
- Release and recording synchronization
- Artist relationship mapping
- Genre and tag integration
- Historical data collection

### **Phase 3: Advanced Features (Week 5-6)**
- Automated synchronization
- Data quality validation
- Performance optimization
- User interface integration

## Conclusion

MusicBrainz provides a robust, legally-safe foundation for comprehensive music data. With no API limits, real-time updates, and rich metadata, it's the perfect complement to Spotify and YouTube APIs for building the ultimate music analytics platform.

The integration will significantly enhance the IK Music platform by providing:
- **Complete artist profiles** with rich metadata
- **Historical performance data** for fantasy leagues
- **Relationship networks** for music discovery
- **Real-time updates** without API costs or limits

This makes MusicBrainz an essential component of the IK Music database model.
