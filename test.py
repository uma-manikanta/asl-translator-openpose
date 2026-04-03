import numpy as np
import tensorflow as tf
import os
from pose_format import Pose
from pose_format.numpy import NumPyPoseBody

# 1. LOAD ASSETS
model = tf.keras.models.load_model("./asl_model_v2.h5")
word_labels = np.load("./labels.npy")

def predict_from_pose_file(pose_path):
    if not os.path.exists(pose_path):
        return f"❌ Error: File {pose_path} not found."

    # --- EXACT LOGIC FROM normalize_data.py ---
    with open(pose_path, "rb") as f:
        pose = Pose.read(f.read(), NumPyPoseBody)
    
    pose.normalize()

    # --- EXACT LOGIC FROM train_asl.ipynb ---
    pose = pose.interpolate(new_fps=24)
    
    p_data = pose.body.data
    person_data = p_data[:, 0, :, :] if p_data.shape[1] > 1 else np.squeeze(p_data, axis=1)
    data = person_data.reshape(person_data.shape[0], -1)
    
    # Pad/Truncate to 60 frames
    if len(data) > 60:
        data = data[:60]
    else:
        padding = np.zeros((60 - len(data), 274))
        data = np.vstack((data, padding))

    # --- INFERENCE ---
    prediction = model.predict(np.expand_dims(data, axis=0), verbose=0)
    
    top_3_idx = np.argsort(prediction[0])[-3:][::-1]
    print(f"\n📊 Top 3 Predictions for {os.path.basename(pose_path)}:")
    for i in top_3_idx:
        print(f"   - {word_labels[i]}: {prediction[0][i]*100:.2f}%")

# --- RUN TEST ---
# Point this to the .pose file associated with your video
predict_from_pose_file("./sign_data/poses_raw/blue/06822.pose")