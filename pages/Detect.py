import json, csv
from pathlib import Path
from datetime import datetime

import streamlit as st
import numpy as np
import tensorflow as tf
from PIL import Image

IMG_SIZE = 224

st.header("📷 Detect E-Waste")

@st.cache_resource
def load_all():
    model = tf.keras.models.load_model("models/ewaste_classifier.keras")
    with open("models/labels.json") as f:
        labels = json.load(f)["class_names"]
    return model, labels

def preprocess(pil_img):
    pil_img = pil_img.convert("RGB").resize((IMG_SIZE, IMG_SIZE))
    arr = tf.keras.preprocessing.image.img_to_array(pil_img)
    # ❗ same as training: MobileNetV2 preprocess_input ([-1, 1] scale)
    arr = tf.keras.applications.mobilenet_v2.preprocess_input(arr)
    return np.expand_dims(arr, axis=0)

model, labels = load_all()

img_file = st.camera_input("Take a picture") or st.file_uploader("Or upload a photo", type=["jpg","jpeg","png"])

if img_file:
    image = Image.open(img_file)
    st.image(image, caption="Captured", use_column_width=True)

    x = preprocess(image)
    preds = model.predict(x, verbose=0)[0]
    order = np.argsort(preds)[::-1]

    pred_label = labels[order[0]]
    conf = float(preds[order[0]])

    st.subheader("🔎 Result")
    st.write(f"**Predicted:** {pred_label}")
    st.write(f"**Confidence:** {conf:.2f}")

    st.write("**Top-3:**")
    for i in order[:3]:
        st.write(f"- {labels[i]}: {preds[i]:.2f}")

    # Save capture + log
    Path("captures").mkdir(exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    save_path = Path("captures") / f"{pred_label}_{ts}.jpg"
    image.convert("RGB").save(save_path)

    log_path = Path("captures") / "detections_log.csv"
    write_header = not log_path.exists()
    with open(log_path, "a", newline="") as f:
        w = csv.writer(f)
        if write_header:
            w.writerow(["timestamp","pred_label","confidence","saved_path"])
        w.writerow([ts, pred_label, f"{conf:.4f}", str(save_path)])

    # Quick add to dataset
    st.divider()
    st.caption("Add this image to your dataset:")
    c1, c2 = st.columns(2)
    with c1:
        if st.button(f"Save to dataset/{pred_label}"):
            d = Path("dataset")/pred_label
            d.mkdir(parents=True, exist_ok=True)
            out = d / f"{ts}.jpg"
            image.convert("RGB").save(out)
            st.success(f"Saved to {out}")
    with c2:
        choice = st.selectbox("Or choose class", labels, index=labels.index(pred_label))
        if st.button("Save to chosen class"):
            d = Path("dataset")/choice
            d.mkdir(parents=True, exist_ok=True)
            out = d / f"{ts}.jpg"
            image.convert("RGB").save(out)
            st.success(f"Saved to {out}")
