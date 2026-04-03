from pose_format import Pose

# 1. Read your raw pose file from the current folder
with open("1307.pose", "rb") as f:
    pose = Pose.read(f.read())

# 2. Normalize (Centers the skeleton and scales by shoulder width)
pose.normalize(pose.header.normalization_info(
    p1=("pose_keypoints_2d", "RShoulder"),
    p2=("pose_keypoints_2d", "LShoulder")
))

# 3. Save the newly normalized data in the current folder
with open("1307_normalized.pose", "wb") as f:
    pose.write(f)

print("✅ Normalization complete! Saved as 1307_normalized.pose in the current folder.")