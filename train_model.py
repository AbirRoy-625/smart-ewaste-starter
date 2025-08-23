# train_model.py (Improved for better detection accuracy)
import os, json
from pathlib import Path
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers

# --- Hyperparameters ---
IMG_SIZE = 224
BATCH_SIZE = 16
VAL_SPLIT = 0.2
SEED = 123

# --- Dataset Path ---
data_root = Path("dataset")
if not data_root.exists():
    raise SystemExit("❌ dataset/ folder not found. Put class folders inside dataset/ (e.g., dataset/keyboard, dataset/mobile).")

# --- Helper: Count images per class ---
VALID_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
def count_images(root: Path):
    counts = {}
    for p in sorted(root.iterdir()):
        if p.is_dir():
            n = sum(1 for f in p.iterdir() if f.is_file() and f.suffix.lower() in VALID_EXTS)
            if n > 0:
                counts[p.name] = n
    return counts

counts = count_images(data_root)
print("\n📦 Dataset class counts:")
for k, v in counts.items():
    print(f"  - {k}: {v}")
if len(counts) < 2:
    raise SystemExit(f"❌ Need at least 2 classes. Found: {list(counts.keys())}")

# --- Build datasets ---
train_ds = tf.keras.utils.image_dataset_from_directory(
    data_root,
    labels="inferred",
    label_mode="int",  # integer labels
    validation_split=VAL_SPLIT,
    subset="training",
    seed=SEED,
    image_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
)

val_ds = tf.keras.utils.image_dataset_from_directory(
    data_root,
    labels="inferred",
    label_mode="int",
    validation_split=VAL_SPLIT,
    subset="validation",
    seed=SEED,
    image_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
)

class_names = train_ds.class_names
num_classes = len(class_names)
print(f"🧠 Classes (order): {class_names}")

# --- Prefetch for speed ---
AUTOTUNE = tf.data.AUTOTUNE
train_ds = train_ds.shuffle(1000).cache().prefetch(AUTOTUNE)
val_ds = val_ds.cache().prefetch(AUTOTUNE)

# --- Handle class imbalance ---
total = sum(counts.get(c, 1) for c in class_names)
class_weights = {}
for idx, cname in enumerate(class_names):
    n = counts.get(cname, 1)
    class_weights[idx] = total / (len(class_names) * max(n, 1))
print(f"⚖️ Class weights: {class_weights}")

# --- Data Augmentation ---
data_augmentation = keras.Sequential(
    [
        layers.RandomFlip("horizontal"),
        layers.RandomRotation(0.1),
        layers.RandomZoom(0.15),
        layers.RandomContrast(0.15),
    ],
    name="augmentation",
)

# --- Build Model (MobileNetV2 Transfer Learning) ---
base = tf.keras.applications.MobileNetV2(
    include_top=False, weights="imagenet", input_shape=(IMG_SIZE, IMG_SIZE, 3)
)
base.trainable = False  # freeze for phase 1

inputs = keras.Input(shape=(IMG_SIZE, IMG_SIZE, 3))
x = data_augmentation(inputs)
x = tf.keras.applications.mobilenet_v2.preprocess_input(x)
x = base(x, training=False)
x = layers.GlobalAveragePooling2D()(x)
x = layers.Dropout(0.3)(x)  # increased dropout to reduce overfitting
outputs = layers.Dense(num_classes, activation="softmax")(x)
model = keras.Model(inputs, outputs)

model.compile(
    optimizer=keras.optimizers.Adam(1e-4),
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"],
)

# --- Train Phase 1 ---
print("🏁 Phase 1: Training with frozen base (10 epochs)…")
cb = [keras.callbacks.EarlyStopping(patience=4, restore_best_weights=True, monitor="val_accuracy")]
history1 = model.fit(train_ds, validation_data=val_ds, epochs=10, class_weight=class_weights, callbacks=cb)

# --- Fine-tuning Phase 2 (if needed) ---
val_acc = max(history1.history.get("val_accuracy", [0]))
if val_acc < 0.92:
    print("🔧 Phase 2: Fine-tuning top layers (unfreeze last ~40 layers)…")
    for layer in base.layers[:-40]:
        layer.trainable = False
    for layer in base.layers[-40:]:
        layer.trainable = True

    model.compile(
        optimizer=keras.optimizers.Adam(1e-5),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    model.fit(train_ds, validation_data=val_ds, epochs=10, class_weight=class_weights, callbacks=cb)

# --- Save Model and Labels ---
Path("models").mkdir(exist_ok=True)
model.save("models/ewaste_classifier.keras")
with open("models/labels.json", "w") as f:
    json.dump({"class_names": class_names}, f, indent=2)

print("✅ Saved model → models/ewaste_classifier.keras")
print("✅ Saved labels → models/labels.json")


# # train_model.py (fixed: uses sparse_categorical_crossentropy)
# import os, json
# from pathlib import Path
# import tensorflow as tf
# from tensorflow import keras
# from tensorflow.keras import layers

# IMG_SIZE = 224
# BATCH_SIZE = 16
# VAL_SPLIT = 0.2
# SEED = 123

# data_root = Path("dataset")
# if not data_root.exists():
#     raise SystemExit("❌ dataset/ folder not found. Put class folders inside dataset/ (e.g., dataset/keyboard, dataset/mobile).")

# # ---- Helper: count images per class (for info + class weights) ----
# VALID_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
# def count_images(root: Path):
#     counts = {}
#     for p in sorted(root.iterdir()):
#         if p.is_dir():
#             n = sum(1 for f in p.iterdir() if f.is_file() and f.suffix.lower() in VALID_EXTS)
#             if n > 0:
#                 counts[p.name] = n
#     return counts

# counts = count_images(data_root)
# print("\n📦 Dataset class counts:")
# for k, v in counts.items():
#     print(f"  - {k}: {v}")
# if len(counts) < 2:
#     raise SystemExit(f"❌ Need at least 2 classes. Found: {list(counts.keys())}")

# # ---- Build datasets (labels are integer IDs) ----
# train_ds = tf.keras.utils.image_dataset_from_directory(
#     data_root,
#     labels="inferred",
#     label_mode="int",       # <— integers, not one-hot
#     validation_split=VAL_SPLIT,
#     subset="training",
#     seed=SEED,
#     image_size=(IMG_SIZE, IMG_SIZE),
#     batch_size=BATCH_SIZE,
# )

# val_ds = tf.keras.utils.image_dataset_from_directory(
#     data_root,
#     labels="inferred",
#     label_mode="int",       # <— integers, not one-hot
#     validation_split=VAL_SPLIT,
#     subset="validation",
#     seed=SEED,
#     image_size=(IMG_SIZE, IMG_SIZE),
#     batch_size=BATCH_SIZE,
# )

# class_names = train_ds.class_names
# num_classes = len(class_names)
# print(f"🧠 Classes (order): {class_names}")

# # ---- Prefetch for speed ----
# AUTOTUNE = tf.data.AUTOTUNE
# train_ds = train_ds.shuffle(1000).prefetch(AUTOTUNE)
# val_ds = val_ds.prefetch(AUTOTUNE)

# # ---- Simple class weights (helps if classes are imbalanced) ----
# total = sum(counts.get(c, 1) for c in class_names)
# class_weights = {}
# for idx, cname in enumerate(class_names):
#     n = counts.get(cname, 1)
#     # inverse frequency scheme
#     class_weights[idx] = total / (len(class_names) * max(n, 1))
# print(f"⚖️ Class weights: {class_weights}")

# # ---- Data augmentation ----
# data_augmentation = keras.Sequential(
#     [
#         layers.RandomFlip("horizontal"),
#         layers.RandomRotation(0.05),
#         layers.RandomZoom(0.1),
#         layers.RandomContrast(0.1),
#     ],
#     name="augmentation",
# )

# # ---- Model (MobileNetV2) ----
# base = tf.keras.applications.MobileNetV2(
#     include_top=False, weights="imagenet", input_shape=(IMG_SIZE, IMG_SIZE, 3)
# )
# base.trainable = False  # freeze for first phase

# inputs = keras.Input(shape=(IMG_SIZE, IMG_SIZE, 3))
# x = data_augmentation(inputs)
# x = tf.keras.applications.mobilenet_v2.preprocess_input(x)
# x = base(x, training=False)
# x = layers.GlobalAveragePooling2D()(x)
# x = layers.Dropout(0.2)(x)
# outputs = layers.Dense(num_classes, activation="softmax")(x)
# model = keras.Model(inputs, outputs)

# model.compile(
#     optimizer=keras.optimizers.Adam(1e-4),
#     loss="sparse_categorical_crossentropy",   # <— FIXED
#     metrics=["accuracy"],
# )

# print("🏁 Phase 1: train with base frozen (8 epochs)…")
# cb = [keras.callbacks.EarlyStopping(patience=3, restore_best_weights=True, monitor="val_accuracy")]
# history1 = model.fit(train_ds, validation_data=val_ds, epochs=8, class_weight=class_weights, callbacks=cb)

# # ---- Optional quick fine-tune top of the base if accuracy is low ----
# val_acc = max(history1.history.get("val_accuracy", [0]))
# if val_acc < 0.90:
#     print("🔧 Phase 2: fine-tune top layers (unfreeze last ~30 layers)")
#     for layer in base.layers[:-30]:
#         layer.trainable = False
#     for layer in base.layers[-30:]:
#         layer.trainable = True

#     model.compile(
#         optimizer=keras.optimizers.Adam(1e-5),
#         loss="sparse_categorical_crossentropy",
#         metrics=["accuracy"],
#     )
#     history2 = model.fit(train_ds, validation_data=val_ds, epochs=6, class_weight=class_weights, callbacks=cb)

# # ---- Save model + labels ----
# Path("models").mkdir(exist_ok=True)
# model.save("models/ewaste_classifier.keras")
# with open("models/labels.json", "w") as f:
#     json.dump({"class_names": class_names}, f, indent=2)

# print("✅ Saved model → models/ewaste_classifier.keras")
# print("✅ Saved labels → models/labels.json")
