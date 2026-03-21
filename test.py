import cv2
import numpy as np
import tensorflow as tf
import mediapipe as mp
import pose_format

# 1. Assets
model = tf.keras.models.load_model("./asl_model_v2.h5")
word_labels = np.load("./labels.npy")
mp_holistic = mp.solutions.holistic

def extract_landmarks_137_fixed(results):
    # AUTHOR'S LOGIC: Must match the training file's 25-70-21-21 order!
    
    # 1. Pose (First 25 points)
    pose = np.array([[res.x, res.y] for res in results.pose_landmarks.landmark])[:25] if results.pose_landmarks else np.zeros((25, 2))
    
    # 2. Face (First 70 points)
    face = np.array([[res.x, res.y] for res in results.face_landmarks.landmark])[:70] if results.face_landmarks else np.zeros((70, 2))
    
    # 3. Left Hand (21 points)
    lh = np.array([[res.x, res.y] for res in results.left_hand_landmarks.landmark]) if results.left_hand_landmarks else np.zeros((21, 2))
    
    # 4. Right Hand (21 points)
    rh = np.array([[res.x, res.y] for res in results.right_hand_landmarks.landmark]) if results.right_hand_landmarks else np.zeros((21, 2))
    
    # Final concatenation: 25 + 70 + 21 + 21 = 137
    return np.concatenate([pose, face, lh, rh])

# 2. Prediction from Video
def predict_video(video_path):
    cap = cv2.VideoCapture(video_path)
    frames = []
    
    with mp_holistic.Holistic() as holistic:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret: break
            
            # Process and extract in the CORRECT order
            res = holistic.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            landmarks = extract_landmarks_137_fixed(res)
            frames.append(landmarks[np.newaxis, np.newaxis, :, :])
    
    cap.release()
    
    # Standard Author's Logic for sequence processing
    seq = np.concatenate(frames, axis=0)
    body = pose_format.numpy.pose_body.NumPyPoseBody(30, seq, np.ones(seq.shape[:3]))
    pose_obj = pose_format.Pose(header=None, body=body)
    
    # Interpolate to 24 FPS
    interpolated = pose_obj.interpolate(new_fps=24)
    data = interpolated.body.data.reshape(interpolated.body.data.shape[0], -1)
    
    # Pad to 60 frames
    if len(data) > 60: data = data[:60]
    else: data = np.pad(data, ((0, 60 - len(data)), (0, 0)))

    # FINAL INFERENCE
    prediction = model.predict(np.expand_dims(data, axis=0), verbose=0)
    idx = np.argmax(prediction)
    return f"Word: {word_labels[idx]} ({prediction[0][idx]*100:.1f}%)"

# --- RUN ---
print(predict_video("3500.mp4"))