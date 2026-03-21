import cv2
import numpy as np
import tensorflow as tf
import mediapipe as mp
import time
from pose_format import Pose
from pose_format.numpy import NumPyPoseBody

# 1. INITIALIZATION & GPU GROWTH
gpus = tf.config.list_physical_devices('GPU')
if gpus:
    try:
        for gpu in gpus:
            tf.config.experimental.set_memory_growth(gpu, True)
    except RuntimeError as e: print(e)

model = tf.keras.models.load_model("./asl_model_v2.h5")
word_labels = np.load("./labels.npy")

# Using separate solutions for speed
mp_hands = mp.solutions.hands
mp_holistic = mp.solutions.holistic
cap = cv2.VideoCapture(0)

# Performance Variables
recording_buffer = []
last_prediction = "Waiting for hands..."
is_recording = False
prev_time = 0

def extract_landmarks(results):
    # Extracts exactly 137 points to match your Day 3 training
    pose = np.array([[res.x, res.y] for res in results.pose_landmarks.landmark]) if results.pose_landmarks else np.zeros((33, 2))
    face = np.array([[res.x, res.y] for res in results.face_landmarks.landmark]) if results.face_landmarks else np.zeros((468, 2))
    lh = np.array([[res.x, res.y] for res in results.left_hand_landmarks.landmark]) if results.left_hand_landmarks else np.zeros((21, 2))
    rh = np.array([[res.x, res.y] for res in results.right_hand_landmarks.landmark]) if results.right_hand_landmarks else np.zeros((21, 2))
    return np.concatenate([face, pose, lh, rh])[:137]

# 2. OPTIMIZED EXECUTION
with mp_hands.Hands(min_detection_confidence=0.7) as hands, \
     mp_holistic.Holistic(min_detection_confidence=0.5) as holistic:
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret: break

        # Calculate FPS
        curr_time = time.time()
        fps = 1 / (curr_time - prev_time) if (curr_time - prev_time) > 0 else 0
        prev_time = curr_time

        # AUTHOR'S LOGIC: Resize for faster processing
        small_frame = cv2.resize(frame, (320, 240))
        rgb_small = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
        
        # Step 1: Fast Hand Detection to trigger
        hand_results = hands.process(rgb_small)
        
        if hand_results.multi_hand_landmarks:
            if not is_recording:
                is_recording = True
                recording_buffer = []
            
            # Step 2: Only run heavy Holistic when hands are actually there
            results = holistic.process(rgb_small)
            landmarks = extract_landmarks(results)
            recording_buffer.append(landmarks[np.newaxis, np.newaxis, :, :])
            
            msg = "RECORDING..."
            color = (0, 255, 255)
        
        elif is_recording:
            # Step 3: Hands gone, process the full sign sequence
            is_recording = False
            if len(recording_buffer) >= 8: # Filter out accidental hand flashes
                seq = np.concatenate(recording_buffer, axis=0)
                body = NumPyPoseBody(fps=fps, data=seq, confidence=np.ones(seq.shape[:3]))
                pose_obj = Pose(header=None, body=body)
                
                # AUTHOR'S LOGIC: Interpolate to the 24 FPS training rhythm
                interpolated = pose_obj.interpolate(new_fps=24)
                data = interpolated.body.data.reshape(interpolated.body.data.shape[0], -1)
                
                # Reshape to (1, 60, 274)
                if len(data) > 60: data = data[:60]
                else:
                    padding = np.zeros((60 - len(data), 274))
                    data = np.vstack((data, padding))
                
                res = model.predict(np.expand_dims(data, axis=0), verbose=0)
                idx = np.argmax(res)
                last_prediction = f"{word_labels[idx]} ({res[0][idx]*100:.1f}%)"
            
            msg = last_prediction
            color = (0, 255, 0)
        else:
            msg = last_prediction
            color = (255, 255, 255)

        # UI Overlay
        cv2.putText(frame, msg, (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        cv2.putText(frame, f"FPS: {int(fps)}", (10, 470), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 1)
        cv2.imshow('RGUKT ASL High-Speed', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'): break

cap.release()
cv2.destroyAllWindows()