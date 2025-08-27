#!/usr/bin/env python3
"""
Enhanced IK Music Artist Analytics Platform Launcher
This script will start your super flashy artist analytics platform!
"""

import os
import sys
import subprocess
from pathlib import Path

def main():
    """Launch the enhanced Streamlit app"""
    
    # Get the directory where this script is located
    script_dir = Path(__file__).parent.absolute()
    
    # Change to the correct directory
    os.chdir(script_dir)
    
    print("🎵🎵🎵 IK Music Artist Analytics Platform 🎵🎵🎵")
    print("=" * 60)
    print("✨ SUPER FLASHY FEATURES:")
    print("   🎭 Interactive Artist Baseball Cards")
    print("   📸 Real Artist Photos from Spotify")
    print("   📰 Latest News Integration")
    print("   🔄 Auto-updates every 5 minutes")
    print("   🌈 Beautiful Animations & Effects")
    print("   📱 Clickable Social Media Links")
    print("   📊 Advanced Analytics & Charts")
    print("=" * 60)
    print(f"📁 Working directory: {script_dir}")
    print("🌐 App will open at: http://localhost:8501")
    print("\n🚀 Starting Enhanced Streamlit App...")
    
    # Find the streamlit executable
    streamlit_paths = [
        "/Users/tdestryk/Library/Python/3.9/bin/streamlit",
        "streamlit",
        "python3 -m streamlit"
    ]
    
    for streamlit_cmd in streamlit_paths:
        try:
            if streamlit_cmd.startswith("python3"):
                # Use python module approach
                cmd = streamlit_cmd.split() + ["run", "enhanced_streamlit_app.py", "--server.port", "8501"]
            else:
                # Use direct streamlit command
                cmd = [streamlit_cmd, "run", "enhanced_streamlit_app.py", "--server.port", "8501"]
            
            print(f"✅ Using: {' '.join(cmd)}")
            print("\n🎉 Your enhanced platform is starting!")
            print("💡 TIP: For real news, get a free API key from https://newsapi.org/")
            print("   Then add NEWS_API_KEY=your_key to your .env file")
            
            subprocess.run(cmd, check=True)
            break
            
        except (subprocess.CalledProcessError, FileNotFoundError):
            continue
    else:
        print("❌ Could not find Streamlit. Please install it first:")
        print("   pip3 install streamlit plotly")
        print("\nOr run manually:")
        print("   python3 -m streamlit run enhanced_streamlit_app.py")

if __name__ == "__main__":
    main()
