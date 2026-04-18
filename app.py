import os
import cv2
import requests
import urllib3
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from werkzeug.utils import secure_filename

# Disable SSL warnings for the project demo
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)
CORS(app)

# --- CONFIGURATION ---
COLAB_URL = "https://sports-crewman-cornhusk.ngrok-free.dev/predict_api"
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/')
def index():
    return render_template('index.html')

def process_and_forward(file_path):
    """Maintains original resolution and sends to Colab with SSL bypass."""
    processed_path = os.path.join(UPLOAD_FOLDER, "to_colab.mp4")
    
    cap = cv2.VideoCapture(file_path)
    # Get original resolution to avoid data loss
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

    headers = {
        "ngrok-skip-browser-warning": "69420",
        "Connection": "keep-alive"
    }

    try:
        with open(processed_path, 'rb') as f:
            print(f"🚀 Sending original quality Pose+Hands video to Colab...")
            files = {'video': (os.path.basename(processed_path), f, 'video/mp4')}
            
            response = requests.post(
                COLAB_URL, 
                files=files, 
                headers=headers,
                verify=False, # Bypasses protocol violations
                timeout=(30, 300) 
            )
        
        if os.path.exists(processed_path): os.remove(processed_path)
        return response.json()
        
    except Exception as e:
        print(f"Laptop Bridge Error: {e}")
        return {"success": False, "error": str(e)}

@app.route('/predict', methods=['POST'])
def predict_webcam():
    file = request.files['video']
    temp_path = os.path.join(UPLOAD_FOLDER, "webcam_temp.webm")
    file.save(temp_path)
    result = process_and_forward(temp_path)
    if os.path.exists(temp_path): os.remove(temp_path)
    return jsonify(result)

@app.route('/upload', methods=['POST'])
def upload_file():
    file = request.files['video']
    filename = secure_filename(file.filename)
    save_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(save_path)
    result = process_and_forward(save_path)
    if os.path.exists(save_path): os.remove(save_path)
    return jsonify(result)

if __name__ == '__main__':
    app.run(port=5000, debug=True)