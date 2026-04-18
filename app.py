import os
import cv2
import requests
import urllib3
import time
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from werkzeug.utils import secure_filename
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)
CORS(app)

# --- CONFIGURATION ---
# 🔴 ACTION: Replace this with your NEW Colab Ngrok URL
COLAB_URL = "https://sports-crewman-cornhusk.ngrok-free.dev/predict_api" 
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def process_and_forward(file_path):
    processed_path = os.path.join(UPLOAD_FOLDER, "to_colab.mp4")
    
    # 1. Video Standardization
    cap = cv2.VideoCapture(file_path)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(processed_path, fourcc, 25.0, (width, height))
    
    while True:
        ret, frame = cap.read()
        if not ret: break
        out.write(frame)
    cap.release()
    out.release()
    
    time.sleep(1.0) # Buffer for file release

    # 2. Setup Session with Retry (Fixes SSL/EOF)
    session = requests.Session()
    retries = Retry(total=5, backoff_factor=1, status_forcelist=[500, 502, 503, 504])
    session.mount("https://", HTTPAdapter(max_retries=retries))

    # 3. Headers (CRITICAL for Ngrok)
    headers = {
        "ngrok-skip-browser-warning": "69420",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    try:
        with open(processed_path, 'rb') as f:
            print(f"🚀 Sending to Colab... (Waiting for OpenPose)")
            # Key MUST be 'video' to match Colab
            files = {'video': ('video.mp4', f, 'video/mp4')}
            
            response = session.post(
                COLAB_URL, 
                files=files, 
                headers=headers,
                verify=False,
                timeout=(10, 600) # 10 min read timeout
            )
            response.raise_for_status()
            result = response.json()
        
        if os.path.exists(processed_path): os.remove(processed_path)
        return result
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return {"success": False, "error": str(e)}

@app.route('/')
def index(): return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict_webcam():
    if 'video' not in request.files:
         return jsonify({"success": False, "error": "No video file in request"}), 400
    file = request.files['video']
    temp_path = os.path.join(UPLOAD_FOLDER, "temp.webm")
    file.save(temp_path)
    res = process_and_forward(temp_path)
    if os.path.exists(temp_path): os.remove(temp_path)
    return jsonify(res)

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'video' not in request.files:
         return jsonify({"success": False, "error": "No video file in request"}), 400
    file = request.files['video']
    save_path = os.path.join(UPLOAD_FOLDER, secure_filename(file.filename))
    file.save(save_path)
    res = process_and_forward(save_path)
    if os.path.exists(save_path): os.remove(save_path)
    return jsonify(res)

if __name__ == '__main__':
    app.run(port=5000, debug=True, threaded=True)
