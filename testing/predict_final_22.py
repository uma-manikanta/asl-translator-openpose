import os
import numpy as np
import tensorflow as tf
from pose_format.utils.openpose import load_openpose_directory

# 1. Setup Local Paths
JSON_DIR = "../1307_jsons"
MODEL_PATH = "../models/asl_model_v2.h5"
LABELS_PATH = "../models/labels.npy"

def process_and_predict():
    if not os.path.exists(JSON_DIR):
        print(f"Error: Could not find the folder {JSON_DIR}")
        return

    print("🔄 1. Loading OpenPose JSONs (with Hand Data)...")
    pose = load_openpose_directory(JSON_DIR, fps=30, width=1920, height=1080)

    print("📐 2. Normalizing Skeleton (Scaling by Shoulders)...")
    pose.normalize(pose.header.normalization_info(
        p1=("pose_keypoints_2d", "RShoulder"),
        p2=("pose_keypoints_2d", "LShoulder")
    ))

    print("⏱️ 3. Adjusting FPS to 24...")
    pose = pose.interpolate(new_fps=24)

    print("📦 4. Flattening and Padding to 60 frames...")
    p_data = pose.body.data
    
    # Handle single person vs multi-person extraction formats
    person_data = p_data[:, 0, :, :] if p_data.shape[1] > 1 else np.squeeze(p_data, axis=1)
    data = person_data.reshape(person_data.shape[0], -1)

    # Pad or truncate to exactly 60 frames
    if len(data) > 60:
        data = data[:60]
    else:
        padding = np.zeros((60 - len(data), data.shape[1]))
        data = np.vstack((data, padding))

    print("🧠 5. Loading Model and Running Prediction...")
    try:
        model = tf.keras.models.load_model(MODEL_PATH)
        word_labels = np.load(LABELS_PATH)
    except Exception as e:
        print(f"❌ Error loading model or labels: {e}")
        return

    # Run Inference
    prediction = model.predict(np.expand_dims(data, axis=0), verbose=0)
    
    # Get top 3 results
    top_3_idx = np.argsort(prediction[0])[-3:][::-1]
    
    print(f"\n📊 Top 3 Predictions for 1307.mp4:")
    for i in top_3_idx:
        print(f"   - {word_labels[i]}: {prediction[0][i]*100:.2f}%")
        
    print(f"\n✅ FINAL RESULT: {word_labels[np.argmax(prediction)]}")

# --- RUN THE PIPELINE ---
if __name__ == "__main__":
    process_and_predict()