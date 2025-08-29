#!/usr/bin/env python3
"""
Minimal Test App - Fresh Virtual Environment
Testing if the hanging issue is resolved
"""

import streamlit as st
import time

def main():
    st.set_page_config(
        page_title="Fresh Test App",
        page_icon="🎵",
        layout="wide"
    )
    
    st.title("🎵 Fresh Test App")
    st.write("Testing if the hanging issue is resolved with fresh virtual environment")
    
    # Simple counter
    if 'counter' not in st.session_state:
        st.session_state.counter = 0
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write(f"Counter: {st.session_state.counter}")
        if st.button("Increment"):
            st.session_state.counter += 1
            st.rerun()
    
    with col2:
        st.write("Current time:")
        st.write(time.strftime("%H:%M:%S"))
    
    # Test basic functionality
    st.subheader("Basic Functionality Test")
    
    # Text input
    name = st.text_input("Enter your name:", "Test User")
    st.write(f"Hello, {name}!")
    
    # Selectbox
    option = st.selectbox(
        "Choose an option:",
        ["Option 1", "Option 2", "Option 3"]
    )
    st.write(f"You selected: {option}")
    
    # Slider
    age = st.slider("Select your age:", 0, 100, 25)
    st.write(f"Age: {age}")
    
    # Checkbox
    if st.checkbox("Show additional info"):
        st.write("This is additional information!")
    
    st.success("✅ App is working! No hanging detected.")
    
    # Performance test
    st.subheader("Performance Test")
    start_time = time.time()
    
    # Simulate some work
    for i in range(1000):
        pass
    
    end_time = time.time()
    st.write(f"Performance test completed in {end_time - start_time:.4f} seconds")

if __name__ == "__main__":
    main()
