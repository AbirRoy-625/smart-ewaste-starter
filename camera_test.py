import streamlit as st

st.title("🎥 Camera Test (Minimal)")
img = st.camera_input("Take a picture")

if img:
    st.image(img, caption="Captured", use_column_width=True)
    st.success("✅ Camera working")