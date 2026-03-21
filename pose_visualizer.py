import os
from pose_format import Pose
from pose_format.numpy import NumPyPoseBody
from pose_format.pose_visualizer import PoseVisualizer

# 1. Setup paths
input_word_dir = "sign_data/poses_normalized/ACCIDENT"
output_vis_dir = "sign_data/normalized_poses_vis/ACCIDENT"
os.makedirs(output_vis_dir, exist_ok=True)

# 2. Iterate through all .pose files for this word
for file_name in os.listdir(input_word_dir):
    if file_name.endswith(".pose"):
        file_path = os.path.join(input_word_dir, file_name)
        
        # AUTHOR'S LOGIC: Read the binary pose file
        with open(file_path, "rb") as f:
            pose = Pose.read(f.read(), NumPyPoseBody)
        
        # AUTHOR'S LOGIC: Initialize the visualizer and save as video
        v = PoseVisualizer(pose)
        output_video_path = os.path.join(output_vis_dir, file_name.replace(".pose", ".mp4"))
        
        # Save the skeletal animation
        v.save_video(output_video_path, v.draw())
        print(f"Visualized: {file_name} -> {output_video_path}")