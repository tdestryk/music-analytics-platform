#!/usr/bin/env python3
"""
Supabase Setup Helper
Helps you configure your Supabase database connection
"""

import os
from dotenv import load_dotenv

def setup_supabase():
    """Interactive setup for Supabase credentials"""
    print("🗄️ Supabase Database Setup")
    print("=" * 40)
    
    print("\n📋 To set up Supabase:")
    print("1. Go to https://supabase.com")
    print("2. Sign up/Login and create a new project")
    print("3. Wait for project to be ready (usually 1-2 minutes)")
    print("4. Go to Settings > Database")
    print("5. Copy the connection details")
    
    print("\n🔑 Required Information:")
    print("- Project Reference (e.g., 'abc123def456')")
    print("- Database Password (set during project creation)")
    
    print("\n📝 Current .env file:")
    
    # Load current .env
    load_dotenv()
    
    current_host = os.getenv('SUPABASE_HOST', 'NOT SET')
    current_password = os.getenv('SUPABASE_PASSWORD', 'NOT SET')
    
    print(f"   SUPABASE_HOST: {current_host}")
    print(f"   SUPABASE_PASSWORD: {current_password}")
    
    if 'NOT SET' in current_host or 'NOT SET' in current_password:
        print("\n⚠️  You need to update your .env file with:")
        print("   SUPABASE_HOST=your_project_ref.supabase.co")
        print("   SUPABASE_PASSWORD=your_database_password")
        print("\n💡 Example:")
        print("   SUPABASE_HOST=abc123def456.supabase.co")
        print("   SUPABASE_PASSWORD=MySecurePassword123!")
        
        print("\n🔧 After updating .env, run:")
        print("   python3 supabase_direct.py")
    else:
        print("\n✅ Supabase credentials are configured!")
        print("   You can now test the connection with:")
        print("   python3 supabase_direct.py")

if __name__ == "__main__":
    setup_supabase()
