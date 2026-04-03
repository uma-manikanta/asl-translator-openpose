from pose_format import Pose
from pose_format.numpy import NumPyPoseBody

# 1. Load the pose file you generated earlier
with open(r"../sign_data/poses_raw/ACCIDENT/00618.pose", "rb") as f:
    pose = Pose.read(f.read(), NumPyPoseBody)

# 2. AUTHOR'S LOGIC: Standardize the scale
# This centers the person at (0,0) and scales body features
pose.normalize()

# 3. MY LOGIC (The Visibility Fix):
# Because the person is at (0,0), they are off-screen.
# We scale them up and move them to the center of a 1000x1000 canvas.
# MY LOGIC (The Visibility Fix):
# Change [500, 500, 0] to [500, 500] to match the 2D (x, y) data
pose.body.data = (pose.body.data * 500) + [500, 500]

# 4. Save the new version
with open("../test_normalized_visible.pose", "wb") as f:
    pose.write(f)

print("Visible normalized pose saved!")