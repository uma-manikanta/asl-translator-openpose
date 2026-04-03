from pptx import Presentation
from pptx.util import Inches, Pt

def generate_asl_ppt():
    prs = Presentation()

    def add_slide(title, bullet_points):
        slide_layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(slide_layout)
        slide.shapes.title.text = title
        tf = slide.placeholders[1].text_frame
        tf.word_wrap = True
        for point in bullet_points:
            p = tf.add_paragraph()
            p.text = point
            p.level = 0

    # Slide 1: Title
    title_slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(title_slide_layout)
    slide.shapes.title.text = "Real-Time ASL Translation System"
    slide.placeholders[1].text = "CSE Department, RGUKT Nuzividu\nTeam Members: [Name 1], [Name 2], [Name 3], [Name 4]"

    # Slide 2: Introduction & Objective
    add_slide("Introduction", [
        "Goal: Bridge the communication gap for the hearing-impaired community.",
        "System: Real-time American Sign Language (ASL) to text conversion.",
        "Scope: Processing complex gestures using deep learning and skeletal tracking."
    ])

    # Slide 3: Dataset Overview
    add_slide("Dataset Strategy", [
        "Primary Training: WLASL (Word-Level American Sign Language) dataset.",
        "Testing: Custom recorded videos to validate real-world performance.",
        "Features: 274-dimension coordinate vectors per frame."
    ])

    # Slide 4: Migration - MediaPipe to OpenPose
    add_slide("Technical Shift: Why OpenPose?", [
        "MediaPipe: High speed but inaccurate keypoint detection in low-resolution or poor lighting.",
        "OpenPose: High-fidelity 137-point skeletal extraction for superior finger-joint tracking.",
        "Optimization: Transitioned to OpenPose to handle diverse environmental conditions."
    ])

    # Slide 5: System Architecture
    add_slide("System Architecture", [
        "Frontend: React-based web interface for live recording and file uploads.",
        "Backend Bridge: Flask server on local laptop managing Ngrok tunnels.",
        "Inference: Google Colab GPU/CPU hosting the Bi-LSTM model.",
        "Model: Bi-Directional LSTM for temporal gesture recognition."
    ])

    # Slide 6: Technical Challenges Faced
    add_slide("Technical Challenges & Solutions", [
        "VRAM Management: Resolved 'CudaSuccess (2 vs 0)' OOM errors by implementing CPU-based extraction.",
        "Network Protocols: Bypassed SSL EOF and Ngrok 'Bad Request' errors with custom headers.",
        "Data Latency: Optimized 4MB video payloads via persistent socket sessions and extended timeouts."
    ])

    # Slide 7: Team Roles & Responsibilities
    add_slide("Team Roles", [
        "Role 1: Data Pipeline & Keypoint Extraction (Normalization & Parsing).",
        "Role 2: Model Architecture & Training (Bi-LSTM Development).",
        "Role 3: Backend & Systems Networking (Flask & Tunnel Management).",
        "Role 4: Frontend UI & Validation (System Testing & Integration)."
    ])

    # Slide 8: Future Scope
    add_slide("Future Roadmap", [
        "Edge Deployment: Porting the system to NVIDIA Jetson for mobile use.",
        "Accuracy: Expanding vocabulary size beyond the current WLASL subset.",
        "Optimization: Multi-threading OpenPose for faster real-time inference."
    ])

    # Slide 9: Conclusion
    add_slide("Conclusion", [
        "Successfully integrated a cross-platform ASL translation pipeline.",
        "Overcame significant GPU memory and networking constraints.",
        "System ready for real-time validation and review."
    ])

    prs.save('ASL_Project_Review.pptx')
    print("PPT generated: ASL_Project_Review.pptx")

generate_asl_ppt()