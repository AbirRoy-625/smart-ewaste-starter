import streamlit as st
import pandas as pd
import os

st.title("📋 Logged E-Waste Items")

DATA_FILE = "ewaste_data.csv"

if os.path.exists(DATA_FILE):
    df = pd.read_csv(DATA_FILE)
    st.dataframe(df, use_container_width=True)
    st.download_button(
        "⬇️ Download CSV",
        df.to_csv(index=False).encode("utf-8"),
        file_name="ewaste_data.csv",
        mime="text/csv",
    )
else:
    st.info("No records yet. Add an item from the other pages.")