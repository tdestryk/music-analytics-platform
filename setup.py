#!/usr/bin/env python3
"""
Setup Script for IK Music Fantasy Platform
Automates the setup process for the platform
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def print_header():
    """Print setup header"""
    print("🎵 IK MUSIC FANTASY PLATFORM SETUP")
    print("=" * 50)
    print("This script will help you set up the platform")
    print("=" * 50)

def check_python_version():
    """Check if Python version is compatible"""
    print("🐍 Checking Python version...")
    
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python {version.major}.{version.minor} detected")
        print("   This platform requires Python 3.8 or higher")
        print("   Please upgrade Python and try again")
        return False
    
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} - Compatible")
    return True

def install_dependencies():
    """Install required Python packages"""
    print("\n📦 Installing dependencies...")
    
    try:
        # Check if pip is available
        subprocess.run([sys.executable, "-m", "pip", "--version"], 
                      check=True, capture_output=True)
    except subprocess.CalledProcessError:
        print("❌ pip not available. Please install pip first.")
        return False
    
    # Install packages
    packages = [
        "spotipy",
        "pandas", 
        "requests",
        "python-dotenv",
        "supabase"
    ]
    
    for package in packages:
        print(f"   Installing {package}...")
        try:
            subprocess.run([
                sys.executable, "-m", "pip", "install", package
            ], check=True, capture_output=True)
            print(f"   ✅ {package} installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"   ❌ Failed to install {package}: {e}")
            return False
    
    print("✅ All dependencies installed successfully")
    return True

def create_env_file():
    """Create .env file with required environment variables"""
    print("\n🔐 Setting up environment variables...")
    
    env_file = Path(".env")
    
    if env_file.exists():
        print("⚠️  .env file already exists")
        overwrite = input("   Do you want to overwrite it? (y/n): ").lower().strip()
        if overwrite != 'y':
            print("   Keeping existing .env file")
            return True
    
    # Get current Spotify credentials
    current_spotify_id = None
    current_spotify_secret = None
    
    if env_file.exists():
        with open(env_file, 'r') as f:
            for line in f:
                if line.startswith('SPOTIPY_CLIENT_ID='):
                    current_spotify_id = line.split('=')[1].strip()
                elif line.startswith('SPOTIPY_CLIENT_SECRET='):
                    current_spotify_secret = line.split('=')[1].strip()
    
    # Create new .env file
    env_content = f"""# IK Music Fantasy Platform Environment Variables
# Spotify API (you already have these)
SPOTIPY_CLIENT_ID={current_spotify_id or 'your_spotify_client_id_here'}
SPOTIPY_CLIENT_SECRET={current_spotify_secret or 'your_spotify_client_secret_here'}

# YouTube API (get from Google Cloud Console)
# 1. Go to https://console.cloud.google.com/
# 2. Create a new project or select existing
# 3. Enable YouTube Data API v3
# 4. Create credentials (API key)
YOUTUBE_API_KEY=your_youtube_api_key_here

# Supabase (get from your Supabase project)
# 1. Go to https://supabase.com
# 2. Create new project
# 3. Run database_schema.sql in SQL editor
# 4. Copy project URL and anon key
SUPABASE_URL=your_supabase_project_url_here
SUPABASE_ANON_KEY=your_supabase_anon_key_here

# Optional: Data collection settings
DATA_COLLECTION_INTERVAL=3600  # seconds (1 hour)
LOG_LEVEL=INFO
"""
    
    with open(env_file, 'w') as f:
        f.write(env_content)
    
    print("✅ .env file created successfully")
    print("   Please update it with your actual API keys")
    return True

def test_spotify_connection():
    """Test Spotify API connection"""
    print("\n🎵 Testing Spotify connection...")
    
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        client_id = os.getenv('SPOTIPY_CLIENT_ID')
        client_secret = os.getenv('SPOTIPY_CLIENT_SECRET')
        
        if not client_id or not client_secret:
            print("⚠️  Spotify credentials not found in .env file")
            return False
        
        if client_id == 'your_spotify_client_id_here':
            print("⚠️  Please update .env file with actual Spotify credentials")
            return False
        
        # Test connection
        import spotipy
        from spotipy.oauth2 import SpotifyClientCredentials
        
        auth_manager = SpotifyClientCredentials(
            client_id=client_id,
            client_secret=client_secret
        )
        sp = spotipy.Spotify(auth_manager=auth_manager)
        
        # Try to get a simple artist
        artist = sp.artist('4q3ewBCX7sLwd24euuV69X')  # Bad Bunny
        if artist:
            print(f"✅ Spotify connection successful")
            print(f"   Test artist: {artist['name']}")
            return True
        else:
            print("❌ Spotify connection failed")
            return False
            
    except Exception as e:
        print(f"❌ Spotify connection error: {str(e)}")
        return False

def create_directories():
    """Create necessary directories"""
    print("\n📁 Creating directories...")
    
    directories = [
        "data_output",
        "logs",
        "exports"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"   ✅ Created {directory}/")
    
    return True

def run_quick_test():
    """Run a quick test of the platform"""
    print("\n🧪 Running quick test...")
    
    try:
        # Test artist list
        from artist_list import ARTISTS, get_all_artist_names
        
        artist_count = len(ARTISTS)
        print(f"   ✅ Artist list loaded: {artist_count} artists")
        
        # Test data collector
        from enhanced_data_collector import MusicDataCollector
        
        collector = MusicDataCollector()
        print("   ✅ Data collector initialized")
        
        # Test with one artist
        test_artist = "Bad Bunny"
        print(f"   🎯 Testing with {test_artist}...")
        
        data = collector.collect_spotify_data(test_artist)
        if data:
            print(f"   ✅ Data collected: {data.get('followers', 0):,} followers")
        else:
            print(f"   ❌ No data collected for {test_artist}")
        
        print("✅ Quick test completed")
        return True
        
    except Exception as e:
        print(f"❌ Quick test failed: {str(e)}")
        return False

def print_next_steps():
    """Print next steps for the user"""
    print("\n🎯 NEXT STEPS")
    print("=" * 50)
    print("1. ✅ Get YouTube API key from Google Cloud Console")
    print("2. ✅ Set up Supabase project and run database_schema.sql")
    print("3. ✅ Update .env file with all API keys")
    print("4. ✅ Test the platform: python demo_showcase.py")
    print("5. ✅ Collect data for all artists: python enhanced_data_collector.py")
    print("6. ✅ Present your demo!")
    print("\n📚 Useful Commands:")
    print("   python demo_showcase.py          # Run platform demo")
    print("   python enhanced_data_collector.py # Collect all data")
    print("   python supabase_integration.py   # Test database connection")
    print("\n🚀 You're ready to go!")

def main():
    """Main setup function"""
    print_header()
    
    # Check Python version
    if not check_python_version():
        return
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Setup failed at dependency installation")
        return
    
    # Create .env file
    if not create_env_file():
        print("❌ Setup failed at environment setup")
        return
    
    # Create directories
    if not create_directories():
        print("❌ Setup failed at directory creation")
        return
    
    # Test Spotify connection
    if not test_spotify_connection():
        print("⚠️  Spotify connection test failed")
        print("   Please check your credentials in .env file")
    
    # Run quick test
    if not run_quick_test():
        print("⚠️  Quick test failed")
        print("   Please check your setup and try again")
    
    # Print next steps
    print_next_steps()

if __name__ == "__main__":
    main()
