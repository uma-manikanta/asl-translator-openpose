import os
from pose_format import Pose
from pose_format.numpy import NumPyPoseBody

# 1. Setup paths
RAW_DIR = "../sign_data/poses_raw"
NORM_DIR = "../sign_data/poses_normalized"

# 2. Process every word folder
for word in os.listdir(RAW_DIR):
    word_path = os.path.join(RAW_DIR, word)
    if not os.path.isdir(word_path):
        continue
        
    save_path = os.path.join(NORM_DIR, word)
    os.makedirs(save_path, exist_ok=True)

    for file in os.listdir(word_path):
        if file.endswith(".pose"):
            with open(os.path.join(word_path, file), "rb") as f:
                # AUTHOR'S LOGIC: Load the binary data
                pose = Pose.read(f.read(), NumPyPoseBody)
            
            # AUTHOR'S LOGIC: Scale by shoulder width & center at (0,0)
            pose.normalize()
            
            # Save the "Model-Ready" version
            with open(os.path.join(save_path, file), "wb") as f:
                pose.write(f)
    
    print(f"Normalized all samples for: {word}")

print("--- DAY 2 DATA PREP COMPLETE ---")