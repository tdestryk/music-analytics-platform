#!/bin/bash
# IK Music Artist Analytics Platform Launcher
# Double-click this file to launch your app!

cd "/Users/tdestryk/Documents/music_data"

echo "🎵🎵🎵 IK Music Artist Analytics Platform 🎵🎵🎵"
echo "================================================="
echo "✨ LAUNCHING YOUR ENHANCED PLATFORM..."
echo "📁 Location: $(pwd)"
echo "🌐 Will open at: http://localhost:8501"
echo "================================================="

# Find and run streamlit
if [ -f "/Users/tdestryk/Library/Python/3.9/bin/streamlit" ]; then
    echo "✅ Found Streamlit - Starting your app..."
    "/Users/tdestryk/Library/Python/3.9/bin/streamlit" run enhanced_streamlit_app.py --server.port 8501
elif command -v streamlit &> /dev/null; then
    echo "✅ Found Streamlit in PATH - Starting your app..."
    streamlit run enhanced_streamlit_app.py --server.port 8501
else
    echo "❌ Streamlit not found. Please install it first:"
    echo "   pip3 install streamlit plotly"
    echo ""
    echo "Press any key to exit..."
    read -n 1
fi
