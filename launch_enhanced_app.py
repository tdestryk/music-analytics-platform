#!/usr/bin/env python3
"""
Launcher for Enhanced IK Music Artist Analytics Platform
This script ensures the app runs from the correct directory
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
    
    print("🎵 Launching Enhanced IK Music Artist Analytics Platform...")
    print(f"📁 Working directory: {script_dir}")
    print("🌐 App will open at: http://localhost:8501")
    print("🔄 Auto-updates every 5 minutes")
    print("\n🚀 Starting Streamlit app...")
    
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
