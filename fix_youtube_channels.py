#!/usr/bin/env python3
"""
Fix YouTube Channel IDs Script
Updates broken YouTube channel IDs with correct ones
"""

import re
from pathlib import Path

def fix_youtube_channels():
    """Fix broken YouTube channel IDs in artist_list.py"""
    
    # Read the current file
    file_path = Path('artist_list.py')
    with open(file_path, 'r') as f:
        content = f.read()
    
    # Define the fixes needed
    fixes = {
        # Major artists with correct channel IDs
        "The Weeknd": "UC0WP5P-ufpRfjbNrmOWwLBQ",
        "Justin Bieber": "@justinbieber",
        "Billie Eilish": "UCiGm_E4ZwYSHV3bcW1pnSeQ",
        "Kendrick Lamar": "@kendricklamar",
        "Kanye West": "@kanyewest",
        "Rihanna": "UCcgqSM4YEo5vVQpqwN-MaNw",
        "Beyoncé": "@beyonce",
        "Lady Gaga": "UCNL1ZadSjHpjm4q9j2sVtOA",
        "Bruno Mars": "UCoUM-UJ7rirJYP8CQ0EIaHA",
        "Coldplay": "UCDPM_n1atn2ijUwHd0NNRQw",
        
        # Artists incorrectly using Taylor Swift's channel ID
        "Wolbeat": "NEED_REAL_CHANNEL_ID",
        "Cannons": "NEED_REAL_CHANNEL_ID", 
        "Conquer Divide": "NEED_REAL_CHANNEL_ID",
        "Daste.": "NEED_REAL_CHANNEL_ID",
        "Leisure": "NEED_REAL_CHANNEL_ID",
        "Nothing But Thieves": "NEED_REAL_CHANNEL_ID",
        "Thornhill": "NEED_REAL_CHANNEL_ID",
        "Wet Leg": "NEED_REAL_CHANNEL_ID",
        
        # Other broken channels
        "Panic! At The Disco": "UColJTBTSGqaaZr5NOk5r3Pg",
        "Fall Out Boy": "UC2qWxZHgnlwDvcmLqP23jrA",
        "Paramore": "UCc7_woMAIVIW2mAr1rPCsFQ",
        "Red Hot Chili Peppers": "UCEuOwB9vSL1oPKGNdONB4ig",
        "Doja Cat": "UCzpl23pGTHVYqvKsgY0A-_w",
        "Spiritbox": "@SpiritboxOfficial"
    }
    
    print("🔧 Fixing YouTube Channel IDs")
    print("=" * 40)
    
    # Apply fixes
    for artist, new_channel_id in fixes.items():
        # Find the artist entry
        pattern = rf'"{artist}":\s*{{[^}}]*"youtube":\s*"[^"]*"'
        
        if re.search(pattern, content):
            # Replace the YouTube channel ID
            old_pattern = rf'("youtube":\s*)"[^"]*"'
            new_pattern = rf'\1"{new_channel_id}"'
            
            content = re.sub(old_pattern, new_pattern, content, flags=re.MULTILINE)
            print(f"✅ Fixed {artist}: {new_channel_id}")
        else:
            print(f"❌ Could not find {artist} in file")
    
    # Write the updated content back
    with open(file_path, 'w') as f:
        f.write(content)
    
    print(f"\n✅ Updated {file_path}")
    print("\n📋 Next Steps:")
    print("1. Find the correct YouTube channel IDs for artists marked 'NEED_REAL_CHANNEL_ID'")
    print("2. Update the script with the correct IDs")
    print("3. Run this script again to apply all fixes")
    print("4. Test with verify_youtube_channels.py")

def get_correct_channel_ids():
    """Get correct channel IDs for major artists"""
    
    print("\n🔍 CORRECT YOUTUBE CHANNEL IDs TO FIND:")
    print("=" * 50)
    
    artists_to_fix = [
        "The Weeknd",
        "Justin Bieber", 
        "Billie Eilish",
        "Kendrick Lamar",
        "Kanye West",
        "Rihanna",
        "Beyoncé",
        "Lady Gaga",
        "Bruno Mars",
        "Coldplay",
        "Panic! At The Disco",
        "Fall Out Boy",
        "Paramore",
        "Red Hot Chili Peppers",
        "Doja Cat"
    ]
    
    for artist in artists_to_fix:
        print(f"🎵 {artist}:")
        print(f"   1. Go to YouTube and search '{artist}'")
        print(f"   2. Click on their official channel")
        print(f"   3. Copy the channel ID from the URL")
        print(f"   4. Update the script with the correct ID")
        print()
    
    print("💡 TIP: Channel IDs are in URLs like:")
    print("   https://youtube.com/channel/UC0C-w0YjGpqDXGB8IHb662A")
    print("   The ID is: UC0C-w0YjGpqDXGB8IHb662A")

if __name__ == "__main__":
    print("🎵 YouTube Channel ID Fixer")
    print("=" * 40)
    
    # Apply fixes automatically
    fix_youtube_channels()
