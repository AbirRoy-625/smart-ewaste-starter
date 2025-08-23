import os
import random
from pathlib import Path

import streamlit as st
import pandas as pd

# --- 🌍 Earth Icon with Tooltip + Toggle Info ---
if "show_info" not in st.session_state:
    st.session_state.show_info = False

col1, col2 = st.columns([8, 1])
with col2:
    if st.button("🌍", help="Do you know?"):
        st.session_state.show_info = not st.session_state.show_info

if st.session_state.show_info:
    st.markdown("""
    ### 🌱 Our E-Waste Journey
    **This Week's Impact**
    - ♻️ **Collected:** 250 kg of e-waste  
    - 🔄 **Recycled:** 180 kg responsibly  
    - 🛑 **Saved:** 90 kg from landfills  

    ✅ Together, we are making Earth greener!
    """)

st.title("🗂️ Dataset Preview")

# --- 1) Find dataset root automatically (supports `dataset/` or `dataset/train/`) ---
root = Path("dataset")
if (root / "train").exists():
    data_root = root / "train"
else:
    data_root = root

if not data_root.exists():
    st.warning("`dataset/` folder not found yet. Create it and add class subfolders like `dataset/keyboard`, `dataset/mobile`, etc.")
    st.stop()

# --- 2) Collect classes (subfolders) and image files ---
VALID_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
classes = [p for p in data_root.iterdir() if p.is_dir()]
classes = sorted(classes, key=lambda p: p.name.lower())

if not classes:
    st.warning(f"No class folders found inside `{data_root}`. Create folders like `{data_root}/keyboard`, `{data_root}/mobile`, etc.")
    st.stop()

def list_images(folder: Path):
    return [p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in VALID_EXTS]

rows = []
class_to_images = {}
total_images = 0

for cls in classes:
    imgs = list_images(cls)
    class_to_images[cls.name] = imgs
    rows.append({"class": cls.name, "count": len(imgs)})
    total_images += len(imgs)

# --- 3) Show counts table + bar chart ---
st.subheader("📊 Class Counts")
df = pd.DataFrame(rows).sort_values("class").reset_index(drop=True)
st.dataframe(df, use_container_width=True)
st.caption(f"Total images: **{total_images}**")

st.bar_chart(df.set_index("class")["count"])

# --- 4) Preview images for one class ---
st.subheader("🔍 Preview Samples")
choice = st.selectbox("Choose a class to preview", options=[r["class"] for r in rows])

samples = class_to_images.get(choice, [])
if not samples:
    st.info(f"No images in `{choice}` yet. Add some to `{data_root / choice}`.")
else:
    if len(samples) == 1:
        st.image(str(samples[0]), caption=samples[0].name, use_container_width=True)
    else:
        n = st.slider("How many to preview", min_value=1, max_value=min(12, len(samples)), value=min(6, len(samples)))
        picks = random.sample(samples, k=n)
        cols = st.columns(3)
        for i, img_path in enumerate(picks):
            with cols[i % 3]:
                st.image(str(img_path), caption=img_path.name, use_container_width=True)

st.success("Tip: add more images (different angles, lighting, backgrounds) to improve model accuracy.")

# --- ♻️ Self Awareness Section (Bottom Left) ---
st.markdown("---")  # separator line

with st.container():
    st.subheader("♻️ Self Awareness")
    tips = [
        "Sort your e-waste separately from household trash.",
        "Donate old but working devices to schools or NGOs.",
        "Remove batteries before disposal – they require special handling.",
        "Look for certified e-waste collection centers in your city.",
        "Avoid burning or dumping e-waste – it releases harmful toxins.",
    ]

    # Pick a random tip each time page refreshes
    import random
    tip = random.choice(tips)

    st.info(f"💡 **Tip:** {tip}")