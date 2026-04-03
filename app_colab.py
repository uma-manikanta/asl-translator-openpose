import os
import cv2
import requests
import urllib3
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from werkzeug.utils import secure_filename

# Disable SSL handshake warnings for the demo
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)
CORS(app)

# --- CONFIGURATION ---
# Your hardcoded Ngrok URL
COLAB_URL = "https://nicolle-numeric-ambiguously.ngrok-free.dev/predict_api"
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/')
def index():
    """Serves the UI from the /templates folder"""
    return render_template('index.html')

def process_and_forward(file_path):
    """Standardizes FPS to 25 but maintains ORIGINAL resolution and quality."""
    processed_path = os.path.join(UPLOAD_FOLDER, "to_colab.mp4")
    
    cap = cv2.VideoCapture(file_path)
    # Get original dimensions
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    # Use 'mp4v' for maximum compatibility without heavy re-encoding
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(processed_path, fourcc, 25.0, (width, height))
    
    while True:
        ret, frame = cap.read()
        if not ret: break
        # Writing the frame exactly as it is (No Resize)
        out.write(frame)
    cap.release()
    out.release()

    # Connection headers to bypass Ngrok's security wall
    headers = {
        "ngrok-skip-browser-warning": "69420",
        "Connection": "keep-alive"
    }

    try:
        with open(processed_path, 'rb') as f:
            print(f"📡 Sending original quality video to Colab...")
            # Naming the file explicitly to avoid 400 errors
            files = {'video': (os.path.basename(processed_path), f, 'video/mp4')}
            
            # (connect_timeout, read_timeout)
            # 30s to connect, 300s to wait for the heavy CPU processing
            response = requests.post(
                COLAB_URL, 
                files=files, 
                headers=headers,
                verify=False, # Fixes the SSLError/EOF issues
                timeout=(30, 300) 
            )
        
        if os.path.exists(processed_path): os.remove(processed_path)
        return response.json()
        
    except Exception as e:
        print(f"🔥 Connection Failed: {e}")
        return {"success": False, "error": f"Tunnel error: {str(e)}"}

@app.route('/predict', methods=['POST'])
def predict_webcam():
    if 'video' not in request.files:
        return jsonify({"success": False, "error": "No video data"}), 400
    
    file = request.files['video']
    temp_path = os.path.join(UPLOAD_FOLDER, "webcam_temp.webm")
    file.save(temp_path)
    
    result = process_and_forward(temp_path)
    if os.path.exists(temp_path): os.remove(temp_path)
    return jsonify(result)

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'video' not in request.files:
        return jsonify({"success": False, "error": "No file uploaded"}), 400
    
    file = request.files['video']
    filename = secure_filename(file.filename)
    save_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(save_path)
    
    result = process_and_forward(save_path)
    if os.path.exists(save_path): os.remove(save_path)
    return jsonify(result)

if __name__ == '__main__':
    print(f"🚀 Bridge Active at http://127.0.0.1:5000")
    app.run(port=5000, debug=True)