import os
from pose_format.utils.openpose import load_openpose_directory

# 1. Setup your paths
# Point this to the folder containing your extracted JSONs
INPUT_JSON_DIR = "../1307_jsons" 

# Name the output file (this will be the raw .pose file)
OUTPUT_POSE_FILE = "./1307.pose"

def convert_to_raw_pose(json_dir, output_file):
    if not os.path.exists(json_dir):
        print(f"❌ Error: Could not find the folder {json_dir}")
        return

    print(f"🔄 Reading OpenPose JSONs from {json_dir}...")
    
    try:
        # 2. Load the JSONs into a single Pose object
        # IMPORTANT: Make sure fps, width, and height match your original 1307.mp4!
        # (We used 30fps and 1920x1080 earlier, adjust if your video was different)
        pose = load_openpose_directory(json_dir, fps=30, width=1920, height=1080)
        
        # 3. Save the Pose object out as a binary .pose file
        with open(output_file, "wb") as f:
            pose.write(f)
            
        print(f"✅ Success! Saved raw pose file to: {output_file}")
        
    except Exception as e:
        print(f"❌ Failed to convert. Error: {e}")

# --- RUN IT ---
convert_to_raw_pose(INPUT_JSON_DIR, OUTPUT_POSE_FILE)