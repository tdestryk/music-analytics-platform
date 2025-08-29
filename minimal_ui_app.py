#!/usr/bin/env python3
"""
Minimal UI App - No Data Collection
Testing if basic Streamlit functionality works without any API calls
"""

import streamlit as st
import time
from datetime import datetime

def main():
    st.set_page_config(
        page_title="Minimal UI Test",
        page_icon="🎵",
        layout="wide"
    )
    
    st.title("🎵 Minimal UI Test")
    st.write("Testing basic Streamlit functionality without data collection")
    
    # Simple session state test
    if 'test_counter' not in st.session_state:
        st.session_state.test_counter = 0
    
    # Basic UI elements
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Basic Controls")
        if st.button("Increment Counter"):
            st.session_state.test_counter += 1
            st.rerun()
        
        st.write(f"Counter: {st.session_state.test_counter}")
        
        # Text input
        name = st.text_input("Enter name:", "Test User")
        st.write(f"Hello, {name}!")
        
        # Selectbox
        option = st.selectbox("Choose option:", ["A", "B", "C"])
        st.write(f"Selected: {option}")
    
    with col2:
        st.subheader("Status")
        st.write(f"Current time: {datetime.now().strftime('%H:%M:%S')}")
        st.write(f"Session state working: ✅")
        st.write(f"Basic UI working: ✅")
        
        # Progress bar
        progress = st.progress(0)
        for i in range(100):
            time.sleep(0.01)
            progress.progress(i + 1)
        st.success("Progress bar test completed!")
    
    # Test more UI elements
    st.subheader("Additional UI Tests")
    
    # Slider
    age = st.slider("Age:", 0, 100, 25)
    st.write(f"Age: {age}")
    
    # Checkbox
    if st.checkbox("Show extra info"):
        st.write("✅ Checkbox working!")
    
    # Radio buttons
    radio_choice = st.radio("Choose one:", ["Option 1", "Option 2", "Option 3"])
    st.write(f"Radio choice: {radio_choice}")
    
    # File uploader (just test the widget)
    uploaded_file = st.file_uploader("Choose a file (test only)")
    if uploaded_file is not None:
        st.write("✅ File uploader working!")
    
    # Success message
    st.success("🎉 All basic UI elements are working!")
    st.info("This confirms Streamlit is functional - the issue was with data collection, not the UI framework")
    
    # Performance test
    st.subheader("Performance Test")
    start_time = time.time()
    
    # Simulate some work
    for i in range(1000):
        pass
    
    end_time = time.time()
    st.write(f"Performance test: {end_time - start_time:.4f} seconds")
    
    if end_time - start_time < 0.1:
        st.success("✅ Performance is good!")
    else:
        st.warning("⚠️ Performance might be slow")

if __name__ == "__main__":
    main()
