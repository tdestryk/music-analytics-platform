#!/usr/bin/env python3
"""
Deployment Script for Streamlit Cloud
Prepares your Music Fantasy Platform for deployment
"""

import os
import subprocess
import sys
from pathlib import Path

def check_git_status():
    """Check if we're in a git repository and if there are changes"""
    print("🔍 Checking Git Status")
    print("=" * 40)
    
    try:
        # Check if we're in a git repo
        result = subprocess.run(['git', 'status'], capture_output=True, text=True)
        if result.returncode != 0:
            print("❌ Not in a git repository")
            print("Please initialize git or navigate to your git repository")
            return False
        
        # Check for changes
        result = subprocess.run(['git', 'diff', '--name-only'], capture_output=True, text=True)
        if result.stdout.strip():
            print("📝 Changes detected:")
            for file in result.stdout.strip().split('\n'):
                if file:
                    print(f"   - {file}")
            return True
        else:
            print("✅ No changes detected")
            return False
            
    except FileNotFoundError:
        print("❌ Git not found. Please install git first.")
        return False

def check_requirements():
    """Check if all requirements are met for deployment"""
    print("\n📋 Checking Requirements")
    print("=" * 40)
    
    requirements = []
    
    # Check if .env file exists
    if Path('.env').exists():
        print("✅ .env file exists")
        requirements.append(True)
    else:
        print("❌ .env file missing")
        requirements.append(False)
    
    # Check if main app file exists
    if Path('enhanced_streamlit_app.py').exists():
        print("✅ Main app file exists")
        requirements.append(True)
    else:
        print("❌ Main app file missing")
        requirements.append(False)
    
    # Check if requirements.txt exists
    if Path('requirements.txt').exists():
        print("✅ requirements.txt exists")
        requirements.append(True)
    else:
        print("❌ requirements.txt missing")
        requirements.append(False)
    
    # Check if .streamlit/config.toml exists
    if Path('.streamlit/config.toml').exists():
        print("✅ Streamlit config exists")
        requirements.append(True)
    else:
        print("❌ Streamlit config missing")
        requirements.append(False)
    
    return all(requirements)

def create_deployment_files():
    """Create any missing deployment files"""
    print("\n📁 Creating Deployment Files")
    print("=" * 40)
    
    # Create .streamlit directory if it doesn't exist
    streamlit_dir = Path('.streamlit')
    streamlit_dir.mkdir(exist_ok=True)
    
    # Create config.toml if it doesn't exist
    config_file = streamlit_dir / 'config.toml'
    if not config_file.exists():
        config_content = """[global]
developmentMode = false

[server]
headless = true
port = 8501
enableCORS = false
enableXsrfProtection = false

[browser]
gatherUsageStats = false

[theme]
primaryColor = "#1f77b4"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
font = "sans serif"

[client]
showErrorDetails = true
"""
        with open(config_file, 'w') as f:
            f.write(config_content)
        print("✅ Created .streamlit/config.toml")
    
    # Create .gitignore if it doesn't exist
    gitignore_file = Path('.gitignore')
    if not gitignore_file.exists():
        gitignore_content = """# Environment variables
.env
.env.local

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environment
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Logs
*.log
logs/

# Data files
*.csv
*.json
data_output/
exports/
"""
        with open(gitignore_file, 'w') as f:
            f.write(gitignore_content)
        print("✅ Created .gitignore")

def prepare_deployment():
    """Prepare everything for deployment"""
    print("\n🚀 Preparing for Deployment")
    print("=" * 40)
    
    # Check requirements
    if not check_requirements():
        print("❌ Requirements not met. Please fix issues above.")
        return False
    
    # Create deployment files
    create_deployment_files()
    
    # Check git status
    has_changes = check_git_status()
    
    if has_changes:
        print("\n📝 Ready to commit changes!")
        print("Run these commands to deploy:")
        print("  git add .")
        print("  git commit -m 'Ready for Streamlit Cloud deployment'")
        print("  git push origin main")
    else:
        print("\n✅ No changes to commit")
        print("Your repository is ready for deployment!")
    
    return True

def show_deployment_instructions():
    """Show deployment instructions"""
    print("\n🌐 Streamlit Cloud Deployment Instructions")
    print("=" * 50)
    
    print("1. 📱 Go to https://share.streamlit.io")
    print("2. 🔐 Sign in with your GitHub account")
    print("3. ➕ Click 'New app'")
    print("4. 📂 Select your repository: music-fantasy-platform")
    print("5. 📄 Set main file path: enhanced_streamlit_app.py")
    print("6. 🚀 Click 'Deploy!'")
    print("\n7. ⚙️ In your app settings, add these secrets:")
    print("   SPOTIPY_CLIENT_ID = your_spotify_client_id")
    print("   SPOTIPY_CLIENT_SECRET = your_spotify_client_secret")
    print("   YOUTUBE_API_KEY = your_youtube_api_key")
    print("   SUPABASE_URL = your_supabase_url")
    print("   SUPABASE_PASSWORD = your_supabase_password")
    print("   LASTFM_API_KEY = your_lastfm_api_key")

def main():
    """Main deployment function"""
    print("🎵 Music Fantasy Platform - Deployment Preparation")
    print("=" * 60)
    
    # Prepare deployment
    if prepare_deployment():
        show_deployment_instructions()
        
        print("\n🎉 Your platform is ready for deployment!")
        print("Follow the instructions above to deploy to Streamlit Cloud.")
    else:
        print("\n❌ Deployment preparation failed.")
        print("Please fix the issues above and try again.")

if __name__ == "__main__":
    main()
