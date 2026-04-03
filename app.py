import os
import shutil
import subprocess
import numpy as np
import tensorflow as tf
import cv2
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from pose_format.utils.openpose import load_openpose_directory

app = Flask(__name__)

# --- 1. SETUP FOLDERS ---
# We use absolute paths now so nothing gets lost
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'temp_videos')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# --- 2. CONFIGURATIONS ---
# We define the OpenPose directory so we can tell it to run from there
OPENPOSE_DIR = r"C:\Users\Uma_Manikanta\3D Objects\ASL_Translator\openpose"
OPENPOSE_EXE = os.path.join(OPENPOSE_DIR, "bin", "OpenPoseDemo.exe")

# --- 3. LOAD MODEL AT STARTUP ---
print("⏳ Loading ASL Model into memory...")
MODEL_PATH = os.path.join(BASE_DIR, "models", "asl_model_v2.h5")
LABELS_PATH = os.path.join(BASE_DIR, "models", "labels.npy")

try:
    model = tf.keras.models.load_model(MODEL_PATH)
    word_labels = np.load(LABELS_PATH)
    print("✅ Model Loaded Successfully!")
except Exception as e:
    print(f"❌ Error loading model: {e}")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    if 'video' not in request.files:
        return jsonify({"success": False, "error": "No video file received"}), 400
    
    file = request.files['video']
    if file.filename == '':
        return jsonify({"success": False, "error": "Empty filename"}), 400

    if file:
        filename = secure_filename(file.filename)
        safe_name = filename.split('.')[0] # remove extension for folder naming
        
        webm_filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        avi_filepath = os.path.join(app.config['UPLOAD_FOLDER'], f"{safe_name}.avi")
        json_dir = os.path.join(app.config['UPLOAD_FOLDER'], f"jsons_{safe_name}")
        
        file.save(webm_filepath)
        os.makedirs(json_dir, exist_ok=True)

        try:
            print(f"🔄 Processing video: {filename}...")

            # --- CONVERT WEBM TO AVI ---
            print("🎬 Converting .webm to .avi for OpenPose...")
            cap = cv2.VideoCapture(webm_filepath)
            fps = cap.get(cv2.CAP_PROP_FPS)
            if fps == 0 or fps != fps:
                fps = 30 
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            
            # XVID is the standard, bulletproof Windows AVI codec
            fourcc = cv2.VideoWriter_fourcc(*'XVID')
            out = cv2.VideoWriter(avi_filepath, fourcc, fps, (width, height))
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                out.write(frame)
                
            cap.release()
            out.release()
            print("✅ Conversion complete!")
            # ---------------------------
            
            # 1. Run OpenPose with absolute paths and cwd!
            cmd = [
                OPENPOSE_EXE,
                "--video", avi_filepath,
                "--write_json", json_dir,
                "--display", "0",
                "--render_pose", "0",
                "--hand"
            ]
            
            # cwd=OPENPOSE_DIR is the magic key that fixes the crash
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=OPENPOSE_DIR)

            # 2. Load JSONs into pose_format
            pose = load_openpose_directory(json_dir, fps=30, width=width, height=height)
            
            # 3. Normalize Skeleton
            pose.normalize(pose.header.normalization_info(
                p1=("pose_keypoints_2d", "RShoulder"),
                p2=("pose_keypoints_2d", "LShoulder")
            ))
            
            # 4. Interpolate and Flatten
            pose = pose.interpolate(new_fps=24)
            p_data = pose.body.data
            person_data = p_data[:, 0, :, :] if p_data.shape[1] > 1 else np.squeeze(p_data, axis=1)
            data = person_data.reshape(person_data.shape[0], -1)

            # 5. Pad/Truncate to 60 frames
            if len(data) > 60:
                data = data[:60]
            else:
                padding = np.zeros((60 - len(data), data.shape[1]))
                data = np.vstack((data, padding))

            # 6. Run the Prediction
            print("🧠 Predicting sign...")
            prediction = model.predict(np.expand_dims(data, axis=0), verbose=0)
            top_idx = np.argmax(prediction[0])
            confidence = prediction[0][top_idx] * 100
            predicted_word = word_labels[top_idx]

            print(f"🎯 Result: {predicted_word} ({confidence:.2f}%)")

            # 7. Clean up temporary files
            shutil.rmtree(json_dir)
            os.remove(webm_filepath)
            os.remove(avi_filepath)

            return jsonify({
                "success": True, 
                "prediction": predicted_word.upper(), 
                "confidence": f"{confidence:.2f}%"
            })

        except Exception as e:
            print(f"❌ Pipeline Error: {e}")
            return jsonify({"success": False, "error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)