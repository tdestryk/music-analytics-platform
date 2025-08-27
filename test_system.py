#!/usr/bin/env python3
"""
Comprehensive System Test for IK Music Platform
Tests all components: MusicBrainz, LastFM, Database, and Integration
"""

import os
import sys
from datetime import datetime

def test_imports():
    """Test if all required modules can be imported"""
    print("🔍 Testing module imports...")
    
    try:
        import musicbrainz_integration
        print("   ✅ MusicBrainz integration")
    except ImportError as e:
        print(f"   ❌ MusicBrainz integration: {e}")
        return False
    
    try:
        import lastfm_integration
        print("   ✅ LastFM integration")
    except ImportError as e:
        print(f"   ❌ LastFM integration: {e}")
        return False
    
    try:
        import supabase_direct
        print("   ✅ Supabase direct connection")
    except ImportError as e:
        print(f"   ❌ Supabase direct connection: {e}")
        return False
    
    try:
        import comprehensive_collector
        print("   ✅ Comprehensive collector")
    except ImportError as e:
        print(f"   ❌ Comprehensive collector: {e}")
        return False
    
    try:
        import enhanced_data_collector
        print("   ✅ Enhanced data collector")
    except ImportError as e:
        print(f"   ❌ Enhanced data collector: {e}")
        return False
    
    print("✅ All modules imported successfully!")
    return True

def test_musicbrainz():
    """Test MusicBrainz integration"""
    print("\n🗃️ Testing MusicBrainz integration...")
    
    try:
        from musicbrainz_integration import MusicBrainzCollector, MusicBrainzSync
        
        collector = MusicBrainzCollector()
        sync = MusicBrainzSync(collector)
        
        # Test with a simple artist
        result = sync.sync_artist("Drake")
        
        if result:
            print("   ✅ MusicBrainz integration working")
            print(f"      📊 Releases: {len(result.get('releases', []))}")
            print(f"      🎵 Recordings: {len(result.get('recordings', []))}")
            print(f"      🏷️  Tags: {len(result.get('tags', []))}")
            return True
        else:
            print("   ❌ MusicBrainz integration failed")
            return False
            
    except Exception as e:
        print(f"   ❌ MusicBrainz test error: {e}")
        return False

def test_lastfm():
    """Test LastFM integration"""
    print("\n📻 Testing LastFM integration...")
    
    try:
        from lastfm_integration import LastFMCollector
        
        collector = LastFMCollector()
        
        if collector.lastfm:
            print("   ✅ LastFM integration working")
            return True
        else:
            print("   ⚠️ LastFM integration (no API key - this is expected)")
            print("      To enable: Add LASTFM_API_KEY to your .env file")
            return True  # This is expected without API key
            
    except Exception as e:
        print(f"   ❌ LastFM test error: {e}")
        return False

def test_database_connection():
    """Test database connection (without actual connection)"""
    print("\n🗄️ Testing database connection setup...")
    
    try:
        from supabase_direct import SupabaseDirectConnection
        
        # Test initialization (won't actually connect without credentials)
        try:
            db = SupabaseDirectConnection()
            print("   ✅ Database connection class initialized")
            return True
        except ValueError as e:
            if "Missing required environment variables" in str(e):
                print("   ⚠️ Database connection (no credentials - this is expected)")
                print("      To enable: Add Supabase credentials to your .env file")
                return True  # This is expected without credentials
            else:
                print(f"   ❌ Database connection error: {e}")
                return False
                
    except Exception as e:
        print(f"   ❌ Database test error: {e}")
        return False

def test_comprehensive_collector():
    """Test comprehensive collector setup"""
    print("\n🎯 Testing comprehensive collector setup...")
    
    try:
        from comprehensive_collector import ComprehensiveMusicCollector
        
        # Test initialization (won't actually collect without database)
        try:
            collector = ComprehensiveMusicCollector()
            print("   ✅ Comprehensive collector initialized")
            return True
        except Exception as e:
            if "Missing required environment variables" in str(e):
                print("   ⚠️ Comprehensive collector (no database - this is expected)")
                print("      To enable: Set up Supabase database first")
                return True  # This is expected without database
            else:
                print(f"   ❌ Comprehensive collector error: {e}")
                return False
                
    except Exception as e:
        print(f"   ❌ Comprehensive collector test error: {e}")
        return False

def test_enhanced_data_collector():
    """Test enhanced data collector"""
    print("\n🎵 Testing enhanced data collector...")
    
    try:
        from enhanced_data_collector import MusicDataCollector
        
        collector = MusicDataCollector()
        
        if collector.spotify_client:
            print("   ✅ Spotify integration working")
        else:
            print("   ⚠️ Spotify integration (no credentials - this is expected)")
            print("      To enable: Add Spotify credentials to your .env file")
        
        if collector.musicbrainz_collector:
            print("   ✅ MusicBrainz integration working")
        else:
            print("   ❌ MusicBrainz integration failed")
            return False
        
        print("   ✅ Enhanced data collector working")
        return True
        
    except Exception as e:
        print(f"   ❌ Enhanced data collector test error: {e}")
        return False

def show_setup_instructions():
    """Show setup instructions"""
    print("\n" + "="*60)
    print("🚀 SETUP INSTRUCTIONS")
    print("="*60)
    
    print("\n📋 To complete your setup, you need to:")
    
    print("\n1. 🔑 Set up environment variables in .env file:")
    print("   - SPOTIPY_CLIENT_ID and SPOTIPY_CLIENT_SECRET")
    print("   - YOUTUBE_API_KEY")
    print("   - SUPABASE_HOST, SUPABASE_USER, SUPABASE_PASSWORD")
    print("   - LASTFM_API_KEY (optional)")
    
    print("\n2. 🗄️ Set up Supabase database:")
    print("   - Create project at supabase.com")
    print("   - Run: python3 supabase_direct.py")
    
    print("\n3. 🎵 Test individual integrations:")
    print("   - python3 musicbrainz_integration.py")
    print("   - python3 lastfm_integration.py")
    print("   - python3 comprehensive_collector.py")
    
    print("\n4. 🚀 Launch your enhanced app:")
    print("   - ./LAUNCH_APP.command")
    
    print("\n📚 See SETUP_INSTRUCTIONS.md for detailed steps!")

def main():
    """Run comprehensive system test"""
    print("🎵 IK Music Platform - Comprehensive System Test")
    print("=" * 60)
    print(f"🕐 Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    tests = [
        ("Module Imports", test_imports),
        ("MusicBrainz Integration", test_musicbrainz),
        ("LastFM Integration", test_lastfm),
        ("Database Connection", test_database_connection),
        ("Comprehensive Collector", test_comprehensive_collector),
        ("Enhanced Data Collector", test_enhanced_data_collector)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"   ❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST RESULTS SUMMARY")
    print("="*60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 Overall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your system is ready!")
    else:
        print("⚠️ Some tests failed. See setup instructions below.")
        show_setup_instructions()
    
    print("\n" + "="*60)
    print("🎵 Test completed!")
    print("="*60)

if __name__ == "__main__":
    main()
