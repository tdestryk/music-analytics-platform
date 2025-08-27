#!/bin/bash

# IK Music Enhanced Platform Launcher
# Double-click this file to launch your enhanced music analytics platform!

# Change to the correct directory
cd "/Users/tdestryk/Documents/music_data"

echo "🎵🎵🎵 IK Music Enhanced Analytics Platform 🎵🎵🎵"
echo "================================================="
echo "✨ LAUNCHING YOUR ENHANCED PLATFORM..."
echo "📁 Location: $(pwd)"
echo "🌐 Will open at: http://localhost:8501"
echo "================================================="

# Check if we're in the right directory
if [ ! -f "enhanced_streamlit_app.py" ]; then
    echo "❌ Error: enhanced_streamlit_app.py not found!"
    echo "   Current directory: $(pwd)"
    echo "   Files in directory:"
    ls -la *.py | head -10
    echo ""
    echo "Press any key to exit..."
    read -n 1
    exit 1
fi

# Find and run streamlit
if [ -f "/Users/tdestryk/Library/Python/3.9/bin/streamlit" ]; then
    echo "✅ Found Streamlit - Starting your enhanced app..."
    "/Users/tdestryk/Library/Python/3.9/bin/streamlit" run enhanced_streamlit_app.py --server.port 8501
elif command -v streamlit &> /dev/null; then
    echo "✅ Found Streamlit in PATH - Starting your enhanced app..."
    streamlit run enhanced_streamlit_app.py --server.port 8501
else
    echo "❌ Streamlit not found. Please install it first:"
    echo "   pip3 install streamlit plotly"
    echo ""
    echo "Press any key to exit..."
    read -n 1
fi
