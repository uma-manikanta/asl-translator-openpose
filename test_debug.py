import pose_format
# Manually inject the class if the circular import is blocking the standard 'from'
Pose = pose_format.Pose 

# For the body
from pose_format.numpy.pose_body import NumPyPoseBody
import numpy as np

# Load one of your ORIGINAL training files
file_path = "./sign_data/poses_normalized/medicine/35461.pose" 

with open(file_path, "rb") as f:
    pose = Pose.read(f.read(), NumPyPoseBody)

print(f"Total points in training file: {pose.header.total_points()}")
print("Components included in this file:")
for component in pose.header.components:
    print(f"- {component.name}: {len(component.points)} points")

# Check the exact shape of the data
print(f"Data shape: {pose.body.data.shape}") # Should be (Frames, People, 137, 2)