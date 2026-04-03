import os
import json
from pose_format.utils.openpose import load_openpose_directory

# 1. Setup your paths (Adjust if your folder names are different)
OPENPOSE_DIR = "../sign_data/pose_per_individual_videos" #file path changed
RAW_POSES_DIR = "../sign_data/poses_raw" #file peth changed

# 2. Load the Master Mapping (The file you copied from the WLASL project)
with open('../WLASL_v0.3.json', 'r') as f: #file path changed
    wlasl_data = json.load(f)

# 3. Get the list of 100 words we care about (WLASL100)
# The author lists these in order in the JSON
for entry in wlasl_data[:100]:
    gloss = entry['gloss'].upper()
    
    # Create the folder for this word in your project
    word_folder = os.path.join(RAW_POSES_DIR, gloss)
    os.makedirs(word_folder, exist_ok=True)

    for instance in entry['instances']:
        video_id = instance['video_id']
        input_path = os.path.join(OPENPOSE_DIR, video_id)

        # AUTHOR'S LOGIC: Only process if the folder actually exists
        if os.path.exists(input_path):
            try:
                # Convert frame JSONs into one .pose file
                pose = load_openpose_directory(input_path, fps=25, width=1000, height=1000)
                
                output_file = os.path.join(word_folder, f"{video_id}.pose")
                with open(output_file, "wb") as f:
                    pose.write(f)
                
                print(f"Success: {gloss} ({video_id})")
            except Exception as e:
                print(f"Skipping {video_id} due to error: {e}")