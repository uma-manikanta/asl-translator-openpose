import cv2
import mediapipe as mp
from pose_format import Pose
from pose_format.numpy import NumPyPoseBody
from pose_format.utils.mediapipe import MediaPipeComponent

# Initialize MediaPipe Holistic
mp_holistic = mp.solutions.holistic

def capture_landmarks(video_source=0):
    cap = cv2.VideoCapture(video_source)
    with mp_holistic.Holistic(min_detection_confidence=0.5, min_tracking_confidence=0.5) as holistic:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret: break

            # Convert to RGB for MediaPipe
            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = holistic.process(image)

            # Check if landmarks are found
            if results.pose_landmarks:
                # In Step 2, we will use 'pose-format' to save these 
                # for now, let's just visualize the 3D depth
                print(f"Wrist Z-depth: {results.pose_landmarks.landmark[15].z}")

            cv2.imshow('Sign Language Extraction', frame)
            if cv2.waitKey(5) & 0xFF == 27: break # Press 'Esc' to quit

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    capture_landmarks()