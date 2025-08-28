#!/usr/bin/env python3
"""
API Configuration Script for Music Fantasy Platform
Helps you configure all required API keys and environment variables
"""

import os
import re
from pathlib import Path

def update_env_file(key, value):
    """Update a specific key in the .env file"""
    env_file = Path('.env')
    
    if not env_file.exists():
        print(f"❌ .env file not found")
        return False
    
    # Read current content
    with open(env_file, 'r') as f:
        content = f.read()
    
    # Check if key exists
    if key in content:
        # Replace existing value
        pattern = rf"^{key}=.*$"
        new_line = f"{key}={value}"
        content = re.sub(pattern, new_line, content, flags=re.MULTILINE)
        print(f"✅ Updated {key}")
    else:
        # Add new key
        content += f"\n{key}={value}"
        print(f"✅ Added {key}")
    
    # Write back to file
    with open(env_file, 'w') as f:
        f.write(content)
    
    return True

def configure_spotify():
    """Configure Spotify API credentials"""
    print("\n🎵 Spotify API Configuration")
    print("=" * 40)
    
    # Check if already configured
    if os.getenv('SPOTIPY_CLIENT_ID') and os.getenv('SPOTIPY_CLIENT_ID') != 'your_spotify_client_id_here':
        print("✅ Spotify already configured")
        return True
    
    print("To get Spotify API credentials:")
    print("1. Go to https://developer.spotify.com/dashboard")
    print("2. Create a new app")
    print("3. Copy Client ID and Client Secret")
    
    client_id = input("\nEnter Spotify Client ID: ").strip()
    client_secret = input("Enter Spotify Client Secret: ").strip()
    
    if client_id and client_secret:
        update_env_file('SPOTIPY_CLIENT_ID', client_id)
        update_env_file('SPOTIPY_CLIENT_SECRET', client_secret)
        return True
    else:
        print("❌ Spotify credentials not provided")
        return False

def configure_youtube():
    """Configure YouTube API key"""
    print("\n📺 YouTube API Configuration")
    print("=" * 40)
    
    # Check if already configured
    if os.getenv('YOUTUBE_API_KEY') and os.getenv('YOUTUBE_API_KEY') != 'your_youtube_api_key_here':
        print("✅ YouTube already configured")
        return True
    
    print("To get YouTube API key:")
    print("1. Go to https://console.cloud.google.com/")
    print("2. Create a new project or select existing")
    print("3. Enable 'YouTube Data API v3'")
    print("4. Create credentials (API key)")
    
    api_key = input("\nEnter YouTube API Key: ").strip()
    
    if api_key:
        update_env_file('YOUTUBE_API_KEY', api_key)
        return True
    else:
        print("❌ YouTube API key not provided")
        return False

def configure_supabase():
    """Configure Supabase database connection"""
    print("\n🗄️ Supabase Configuration")
    print("=" * 40)
    
    # Check if already configured
    if os.getenv('SUPABASE_URL') and os.getenv('SUPABASE_URL') != 'your_supabase_project_url_here':
        print("✅ Supabase already configured")
        return True
    
    print("To get Supabase credentials:")
    print("1. Go to https://supabase.com")
    print("2. Create new project")
    print("3. Go to Settings → Database")
    print("4. Copy project URL and database password")
    
    project_url = input("\nEnter Supabase Project URL: ").strip()
    password = input("Enter Database Password: ").strip()
    
    if project_url and password:
        update_env_file('SUPABASE_URL', project_url)
        update_env_file('SUPABASE_PASSWORD', password)
        return True
    else:
        print("❌ Supabase credentials not provided")
        return False

def configure_lastfm():
    """Configure LastFM API key"""
    print("\n📻 LastFM API Configuration")
    print("=" * 40)
    
    # Check if already configured
    if os.getenv('LASTFM_API_KEY'):
        print("✅ LastFM already configured")
        return True
    
    print("To get LastFM API key:")
    print("1. Go to https://www.last.fm/api")
    print("2. Create an application")
    print("3. Copy your API key")
    
    api_key = input("\nEnter LastFM API Key: ").strip()
    
    if api_key:
        update_env_file('LASTFM_API_KEY', api_key)
        return True
    else:
        print("❌ LastFM API key not provided")
        return False

def test_configuration():
    """Test the current configuration"""
    print("\n🧪 Testing Configuration")
    print("=" * 40)
    
    from dotenv import load_dotenv
    load_dotenv()
    
    # Test each service
    services = {
        'Spotify': bool(os.getenv('SPOTIPY_CLIENT_ID') and os.getenv('SPOTIPY_CLIENT_ID') != 'your_spotify_client_id_here'),
        'YouTube': bool(os.getenv('YOUTUBE_API_KEY') and os.getenv('YOUTUBE_API_KEY') != 'your_youtube_api_key_here'),
        'Supabase': bool(os.getenv('SUPABASE_URL') and os.getenv('SUPABASE_URL') != 'your_supabase_project_url_here'),
        'LastFM': bool(os.getenv('LASTFM_API_KEY'))
    }
    
    for service, configured in services.items():
        status = "✅ Configured" if configured else "❌ Not configured"
        print(f"{service}: {status}")
    
    return all(services.values())

def main():
    """Main configuration function"""
    print("🎵 Music Fantasy Platform - API Configuration")
    print("=" * 60)
    
    print("This script will help you configure all required API keys.")
    print("You can skip any service by pressing Enter without input.")
    
    # Configure each service
    configure_spotify()
    configure_youtube()
    configure_supabase()
    configure_lastfm()
    
    # Test configuration
    if test_configuration():
        print("\n🎉 All services configured successfully!")
        print("You can now deploy to Streamlit Cloud!")
    else:
        print("\n⚠️ Some services are not configured.")
        print("You can still deploy, but some features may not work.")
    
    print("\nNext steps:")
    print("1. Test locally: python3 test_integration.py")
    print("2. Push to GitHub")
    print("3. Deploy to Streamlit Cloud")
    print("4. Configure environment variables in Streamlit Cloud")

if __name__ == "__main__":
    main()
