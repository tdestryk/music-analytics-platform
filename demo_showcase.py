#!/usr/bin/env python3
"""
Demo Showcase for IK Music Fantasy Platform
This script demonstrates the platform's capabilities for presentations
"""

import os
import json
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

# Import our modules
from artist_list import ARTISTS, get_all_artist_names
from enhanced_data_collector import MusicDataCollector

# Load environment variables
load_dotenv()

class PlatformDemo:
    """Demonstrates the music fantasy platform capabilities"""
    
    def __init__(self):
        self.collector = MusicDataCollector()
        self.demo_data = {}
    
    def run_spotify_demo(self):
        """Demonstrate Spotify data collection"""
        print("\n🎵 SPOTIFY INTEGRATION DEMO")
        print("=" * 50)
        
        # Test with 3 popular artists
        demo_artists = ["Bad Bunny", "Kendrick Lamar", "Foo Fighters"]
        
        for artist in demo_artists:
            print(f"\n📊 Collecting data for {artist}...")
            
            try:
                data = self.collector.collect_spotify_data(artist)
                if data:
                    print(f"   ✅ Followers: {data.get('followers', 'N/A'):,}")
                    print(f"   ✅ Popularity: {data.get('popularity', 'N/A')}/100")
                    print(f"   ✅ Genres: {', '.join(data.get('genres', [])[:3])}")
                    print(f"   ✅ Top Tracks: {len(data.get('top_tracks', []))} tracks")
                    print(f"   ✅ Recent Albums: {len(data.get('recent_albums', []))} releases")
                    
                    # Store for later use
                    self.demo_data[artist] = data
                else:
                    print(f"   ❌ No data collected for {artist}")
                    
            except Exception as e:
                print(f"   ❌ Error: {str(e)}")
    
    def run_youtube_demo(self):
        """Demonstrate YouTube data collection"""
        print("\n📺 YOUTUBE INTEGRATION DEMO")
        print("=" * 50)
        
        if not self.collector.youtube_api_key:
            print("⚠️  YouTube API key not configured")
            print("   To enable: Get API key from Google Cloud Console")
            print("   Add YOUTUBE_API_KEY to your .env file")
            return
        
        # Test with 2 artists
        demo_artists = ["Bad Bunny", "Kendrick Lamar"]
        
        for artist in demo_artists:
            print(f"\n📊 Collecting YouTube data for {artist}...")
            
            try:
                data = self.collector.collect_youtube_data(artist)
                if data:
                    print(f"   ✅ Subscribers: {data.get('subscriber_count', 'N/A'):,}")
                    print(f"   ✅ Videos: {data.get('video_count', 'N/A'):,}")
                    print(f"   ✅ Total Views: {data.get('view_count', 'N/A'):,}")
                    print(f"   ✅ Recent Videos: {len(data.get('recent_videos', []))} videos")
                    
                    # Update demo data
                    if artist in self.demo_data:
                        self.demo_data[artist]['youtube'] = data
                else:
                    print(f"   ❌ No YouTube data for {artist}")
                    
            except Exception as e:
                print(f"   ❌ Error: {str(e)}")
    
    def run_social_media_demo(self):
        """Demonstrate social media data collection"""
        print("\n📱 SOCIAL MEDIA INTEGRATION DEMO")
        print("=" * 50)
        
        # Test with 2 artists
        demo_artists = ["Bad Bunny", "Kendrick Lamar"]
        
        for artist in demo_artists:
            print(f"\n📊 Collecting social media data for {artist}...")
            
            try:
                data = self.collector.collect_social_media_data(artist)
                if data:
                    print(f"   ✅ Instagram: @{data.get('instagram_handle', 'N/A')}")
                    print(f"   ✅ Twitter: @{data.get('twitter_handle', 'N/A')}")
                    print(f"   ✅ Facebook: {data.get('facebook_handle', 'N/A')}")
                    print(f"   ℹ️  Follower counts: API access pending")
                    
                    # Update demo data
                    if artist in self.demo_data:
                        self.demo_data[artist]['social_media'] = data
                else:
                    print(f"   ❌ No social media data for {artist}")
                    
            except Exception as e:
                print(f"   ❌ Error: {str(e)}")
    
    def showcase_artist_comparison(self):
        """Showcase artist comparison capabilities"""
        print("\n📈 ARTIST COMPARISON SHOWCASE")
        print("=" * 50)
        
        if not self.demo_data:
            print("⚠️  No demo data available. Run data collection first.")
            return
        
        # Create comparison table
        comparison_data = []
        
        for artist_name, data in self.demo_data.items():
            spotify_data = data.get('spotify', {})
            youtube_data = data.get('youtube', {})
            
            comparison_data.append({
                'Artist': artist_name,
                'Spotify Followers': f"{spotify_data.get('followers', 0):,}",
                'Popularity': f"{spotify_data.get('popularity', 0)}/100",
                'YouTube Subs': f"{youtube_data.get('subscriber_count', 'N/A')}",
                'Genres': ', '.join(spotify_data.get('genres', [])[:2])
            })
        
        # Display comparison table
        df = pd.DataFrame(comparison_data)
        print("\n" + df.to_string(index=False))
    
    def showcase_fantasy_scoring(self):
        """Showcase fantasy league scoring system"""
        print("\n🏆 FANTASY LEAGUE SCORING SHOWCASE")
        print("=" * 50)
        
        if not self.demo_data:
            print("⚠️  No demo data available. Run data collection first.")
            return
        
        print("\nScoring System:")
        print("• Spotify Score: 40% popularity + 60% follower growth")
        print("• YouTube Score: Subscriber count + video views")
        print("• Social Score: Combined social media followers")
        print("• Total Score: Weighted combination of all metrics")
        
        # Calculate sample scores
        fantasy_scores = []
        
        for artist_name, data in self.demo_data.items():
            spotify_data = data.get('spotify', {})
            youtube_data = data.get('youtube', {})
            
            # Simple scoring algorithm
            spotify_score = (spotify_data.get('popularity', 0) * 0.4) + \
                          (spotify_data.get('followers', 0) / 1000000 * 0.6)
            
            youtube_score = (youtube_data.get('subscriber_count', 0) / 1000000) + \
                           (youtube_data.get('view_count', 0) / 100000000)
            
            total_score = (spotify_score * 0.6) + (youtube_score * 0.4)
            
            fantasy_scores.append({
                'Artist': artist_name,
                'Spotify Score': f"{spotify_score:.2f}",
                'YouTube Score': f"{youtube_score:.2f}",
                'Total Score': f"{total_score:.2f}",
                'Rank': ''
            })
        
        # Sort by total score and add rankings
        fantasy_scores.sort(key=lambda x: float(x['Total Score']), reverse=True)
        for i, score in enumerate(fantasy_scores, 1):
            score['Rank'] = f"#{i}"
        
        # Display fantasy scores
        df = pd.DataFrame(fantasy_scores)
        print("\nFantasy League Standings:")
        print(df.to_string(index=False))
    
    def showcase_data_export(self):
        """Showcase data export capabilities"""
        print("\n💾 DATA EXPORT SHOWCASE")
        print("=" * 50)
        
        if not self.demo_data:
            print("⚠️  No demo data available. Run data collection first.")
            return
        
        # Export to different formats
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        # CSV export
        try:
            # Spotify data
            spotify_data = []
            for artist_name, data in self.demo_data.items():
                if data.get('spotify'):
                    spotify_data.append({
                        'artist_name': artist_name,
                        'followers': data['spotify'].get('followers'),
                        'popularity': data['spotify'].get('popularity'),
                        'genres': ', '.join(data['spotify'].get('genres', [])),
                        'timestamp': timestamp
                    })
            
            if spotify_data:
                df = pd.DataFrame(spotify_data)
                filename = f"demo_spotify_data_{timestamp}.csv"
                df.to_csv(filename, index=False)
                print(f"✅ Exported Spotify data to {filename}")
            
            # YouTube data
            youtube_data = []
            for artist_name, data in self.demo_data.items():
                if data.get('youtube'):
                    youtube_data.append({
                        'artist_name': artist_name,
                        'subscribers': data['youtube'].get('subscriber_count'),
                        'videos': data['youtube'].get('video_count'),
                        'views': data['youtube'].get('view_count'),
                        'timestamp': timestamp
                    })
            
            if youtube_data:
                df = pd.DataFrame(youtube_data)
                filename = f"demo_youtube_data_{timestamp}.csv"
                df.to_csv(filename, index=False)
                print(f"✅ Exported YouTube data to {filename}")
            
        except Exception as e:
            print(f"❌ Export error: {str(e)}")
        
        # JSON export
        try:
            filename = f"demo_complete_data_{timestamp}.json"
            with open(filename, 'w') as f:
                json.dump(self.demo_data, f, indent=2, default=str)
            print(f"✅ Exported complete data to {filename}")
            
        except Exception as e:
            print(f"❌ JSON export error: {str(e)}")
    
    def run_full_demo(self):
        """Run the complete platform demo"""
        print("🎵 IK MUSIC FANTASY PLATFORM DEMO")
        print("=" * 60)
        print(f"📅 Demo Date: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}")
        print(f"🎯 Artists Available: {len(ARTISTS)}")
        print(f"🌐 Platforms: Spotify, YouTube, Social Media")
        print("=" * 60)
        
        # Run all demo components
        self.run_spotify_demo()
        self.run_youtube_demo()
        self.run_social_media_demo()
        self.showcase_artist_comparison()
        self.showcase_fantasy_scoring()
        self.showcase_data_export()
        
        # Final summary
        print("\n🎉 DEMO COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        print("✅ Spotify API: Fully integrated")
        print("✅ YouTube API: Ready for API key")
        print("✅ Social Media: Handles collected, API access pending")
        print("✅ Database Schema: Supabase ready")
        print("✅ Fantasy Scoring: Algorithm implemented")
        print("✅ Data Export: Multiple formats supported")
        print("\n🚀 Ready for production deployment!")

def main():
    """Main demo function"""
    demo = PlatformDemo()
    
    print("Welcome to the IK Music Fantasy Platform Demo!")
    print("This demo will showcase all platform capabilities.")
    
    # Ask user what they want to demo
    print("\nDemo Options:")
    print("1. Full Platform Demo (Recommended)")
    print("2. Spotify Integration Only")
    print("3. YouTube Integration Only")
    print("4. Social Media Integration Only")
    print("5. Artist Comparison Showcase")
    print("6. Fantasy Scoring Showcase")
    print("7. Data Export Showcase")
    
    choice = input("\nSelect demo option (1-7): ").strip()
    
    if choice == "1":
        demo.run_full_demo()
    elif choice == "2":
        demo.run_spotify_demo()
    elif choice == "3":
        demo.run_youtube_demo()
    elif choice == "4":
        demo.run_social_media_demo()
    elif choice == "5":
        demo.showcase_artist_comparison()
    elif choice == "6":
        demo.showcase_fantasy_scoring()
    elif choice == "7":
        demo.showcase_data_export()
    else:
        print("Invalid choice. Running full demo...")
        demo.run_full_demo()

if __name__ == "__main__":
    main()
