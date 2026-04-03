from pptx import Presentation
from pptx.util import Inches, Pt

# Create presentation object
prs = Presentation()

def add_slide(title_text, bullet_points):
    slide_layout = prs.slide_layouts[1] # Title and Content layout
    slide = prs.slides.add_slide(slide_layout)
    title = slide.shapes.title
    title.text = title_text
    
    tf = slide.placeholders[1].text_frame
    tf.word_wrap = True
    
    for point in bullet_points:
        p = tf.add_paragraph()
        p.text = point
        p.level = 0

# --- Slide 1: Title Slide ---
title_slide_layout = prs.slide_layouts[0]
slide = prs.slides.add_slide(title_slide_layout)
slide.shapes.title.text = "Real-Time American Sign Language (ASL) Translation System"
slide.placeholders[1].text = "High-Fidelity Gesture Recognition using OpenPose and Bi-LSTM\n\nDepartment of CSE, RGUKT Nuzividu\nTeam: [Names Here]"

# --- Slide 2: Introduction & Motivation ---
add_slide("Introduction & Motivation", [
    "Problem: Significant communication gap between the hearing-impaired community and the general public.",
    "Objective: Developing a non-intrusive, vision-based system for real-time ASL-to-text conversion.",
    "Target: Enhancing accessibility in healthcare, education, and public services."
])

# --- Slide 3: Existing Solution and their limitations ---
add_slide("Existing Solution and their limitations", [
    "Wearable Sensors: High cost and physically intrusive, making them impractical for daily use.",
    "Standard CNNs: Primarily focus on spatial data and fail to capture the temporal (time-based) movement of signs.",
    "MediaPipe: High-speed but exhibited significant jitter and lost tracking during tests with low-resolution videos."
])

# --- Slide 4: Proposed Solution ---
add_slide("Proposed Solution", [
    "Dataset: Built using the WLASL (Word-Level American Sign Language) dataset.",
    "Tracking: OpenPose for precise 137-point skeletal extraction, ensuring finger-joint (distal phalanges) accuracy.",
    "Architecture: Bi-Directional LSTM (Bi-LSTM) to process 60-frame temporal sequences.",
    "Deployment: Hybrid Flask/Ngrok bridge for real-time cloud-to-local inference."
])

# --- Slide 5: System Architecture ---
add_slide("System Architecture", [
    "Client Side: Web interface for video capture via live recording or file upload.",
    "Local Backend: Handles initial video receipt and forwards data to the remote environment.",
    "Tunneling Service: Securely bridges the local server to the cloud server.",
    "Remote Server: Runs the Inference Pipeline (Feature Extraction -> Normalization -> Model Prediction)."
])

# --- Slide 6: Architecture Rationale ---
add_slide("Architecture Rationale", [
    "Hybrid Processing: Offloads heavy computation to the remote server to prevent local hardware lag.",
    "Bi-LSTM Selection: Better capture of long-term temporal dependencies in 60-frame sequences compared to standard RNNs.",
    "Remote Tunneling: Scalable way to bridge local video capture with high-performance cloud inference."
])

# --- Slide 7: Data Pipeline ---
add_slide("Data Pipeline", [
    "Video Acquisition: Captures gestures via webcam at a consistent 25 FPS.",
    "Skeletal Tracking: OpenPose extracts 137 keypoints (Body, Hands, and Face) per frame.",
    "Feature Vectorization: Converts raw coordinates into 274-dimension vectors with spatial normalization.",
    "Temporal Sequencing: Groups frames into fixed-length sequences of 60 frames (using padding/truncation)."
])

# --- Slide 8: Technology Stack & Hardware Requirements ---
add_slide("Technology Stack & Hardware Requirements", [
    "Frontend & Backend: React.js, Flask (Python).",
    "AI Frameworks: OpenPose, TensorFlow/Keras, OpenCV.",
    "Utilities: Ngrok (Tunneling), Google Colab (Remote Processing).",
    "Hardware (Client): Standard Laptop/HD Webcam (720p/1080p).",
    "Hardware (Server): NVIDIA Tesla T4 GPU or higher with 12GB+ VRAM."
])

# --- Slide 9: Dataset and Preprocessing ---
add_slide("Dataset and Preprocessing", [
    "WLASL Dataset: Collection of videos for Word-Level ASL recognition.",
    "Coordinate Normalization: Scaling skeletal points for distance and camera angle invariance.",
    "Time Fixing: Standardizing every video to exactly 60 frames using padding/truncation.",
    "Feature Prep: Converting points into numerical lists for model processing."
])

# --- Slide 10: Model Architecture (Bi-LSTM) ---
add_slide("Model Architecture (Bi-LSTM)", [
    "Sequence Processing: Analyzes movements over time rather than single images.",
    "Bi-LSTM Layer: Reads gestures forward and backward to capture full context.",
    "Hidden Layers: Learns complex hand patterns and transition dynamics.",
    "Output Layer: Predicts the most likely sign based on probability scores."
])

# --- Slide 11: Training and Experimental Results ---
add_slide("Training and Experimental Results", [
    "Performance Metrics: Accuracy, Precision, Recall, and F1-Score.",
    "Training Outcome: Minimized 'Loss' over 50+ epochs for stable predictions.",
    "Validation: Achieved high precision on the WLASL subset.",
    "Real-World Success: Confirmed accurate word predictions via manual video uploads."
])

# --- Slide 12: Performance Analysis (Confusion Matrix) ---
add_slide("Performance Analysis (Confusion Matrix)", [
    "Visual Analysis: Heatmap showing Actual vs. Predicted signs.",
    "Diagonal Strength: Indicates high correctness in word classification.",
    "Error Identification: Pinpoints specific signs with similar hand shapes for further tuning.",
    "Confirmation: Validates the Bi-LSTM's ability to distinguish temporal movements."
])

# --- Slide 13: Implementation Challenges ---
add_slide("Implementation Challenges", [
    "Hardware Limits: Solved GPU VRAM (OOM) errors by optimizing frame handling.",
    "Connection Issues: Fixed SSL/400 Bad Request errors with custom network headers.",
    "Video Quality: Overcame low-res jitter by migrating from MediaPipe to OpenPose.",
    "Timing Sync: Standardized inconsistent camera speeds to a steady 25 FPS."
])

# --- Slide 14: Project Limitations ---
add_slide("Project Limitations", [
    "Environmental Sensitivity: Accuracy decreases in low-light or cluttered backgrounds.",
    "Vocabulary Constraints: Currently limited to a specific subset of the WLASL dataset.",
    "Network Latency: Real-time performance is dependent on high-speed internet for tunneling.",
    "Hardware Dependence: Requires a dedicated remote GPU for smooth inference."
])

# --- Slide 15: Conclusion ---
add_slide("Conclusion", [
    "Functional Integration: Developed an end-to-end hybrid local-cloud ASL translator.",
    "Technical Validation: Proved OpenPose and Bi-LSTM efficiency for temporal gesture tracking.",
    "Accessibility: Provides a scalable foundation for future assistive communication tools.",
    "Social Impact: Bridges the gap for the hearing-impaired community."
])

# --- Slide 16: References ---
add_slide("References", [
    "WLASL: Li et al. (2020) - 'Word-Level American Sign Language Recognition'.",
    "OpenPose: Cao et al. (2017) - 'Realtime Multi-Person 2D Pose Estimation'.",
    "Bi-LSTM: Hochreiter & Schmidhuber (1997) - 'Long Short-Term Memory'.",
    "Documentation: React.js, Flask, Ngrok, and TensorFlow Official Docs."
])

# Save the presentation
prs.save('ASL_Translation_Presentation.pptx')
print("Presentation generated successfully!")