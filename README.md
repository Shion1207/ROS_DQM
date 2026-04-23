# robot_arm_bot
Package ROS 2 Humble mo phong mot robot di dong 3 banh omni, co tay may 2 khop quay, camera, LiDAR va IMU. Goi nay duoc to chuc de nop bai giua ky theo huong package doc lap, co `urdf`, `meshes`, `worlds`, `launch`, `rviz` va cac node dieu khien.

### Bat buoc

Package nay can ROS 2 Humble va cac goi sau de build/chay:

- `gazebo_ros`
- `robot_state_publisher`
- `joint_state_publisher_gui`
- `rviz2`
- `tf2_ros`
- `rclpy`
- `geometry_msgs`
- `sensor_msgs`
- `nav_msgs`
- `trajectory_msgs`
- `std_msgs`

Lenh cai nhanh:

```bash
sudo apt update
sudo apt install \
  ros-humble-gazebo-ros \
  ros-humble-robot-state-publisher \
  ros-humble-joint-state-publisher-gui \
  ros-humble-rviz2 \
  ros-humble-tf2-ros \
  ros-humble-rclpy \
  ros-humble-geometry-msgs \
  ros-humble-sensor-msgs \
  ros-humble-nav-msgs \
  ros-humble-trajectory-msgs \
  ros-humble-std-msgs
```

### Tuy chon de test va quan sat

Neu muon xem camera, topic va mot so plugin giao dien:

```bash
sudo apt install \
  ros-humble-rqt \
  ros-humble-rqt-common-plugins \
  ros-humble-rqt-image-view
```

Neu muon ve do thi du lieu IMU:

```bash
sudo apt install ros-humble-rqt-plot
```

### Luu y

- Ban hien tai `khong dung ros2_control`, nen khong can cai `ros-humble-ros2-control` hay `ros-humble-ros2-controllers` de chay package nay.
- Chuyen dong de hien tai dung plugin `gazebo_ros_planar_move`.
- Dieu khien tay may hien tai dung plugin `gazebo_ros_joint_pose_trajectory`.

## Build

```bash
cd /home/user/robot_arm_bot
source /opt/ros/humble/setup.bash
colcon build --packages-select robot_arm_bot
source install/setup.bash
```

## Chay nhanh

Che do tu dong, base di hinh chu nhat va mo RViz:

```bash
cd /home/user/robot_arm_bot
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 launch robot_arm_bot sim.launch.py base_mode:=auto start_rviz:=true
```

Che do dieu khien bang ban phim:

```bash
cd /home/user/robot_arm_bot
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 launch robot_arm_bot sim.launch.py base_mode:=manual enable_keyboard:=true start_rviz:=true
```

Phim dieu khien:

- `w`: di toi
- `s`: di lui
- `a`: quay trai
- `d`: quay phai
- `x`: dung
- `q`: thoat node ban phim

Khi khong con `Twist` moi, robot se dung trong che do `manual`.

## Test sensor

LiDAR:

```bash
ros2 topic hz /scan
ros2 topic echo /scan --once
```

Camera:

```bash
ros2 topic hz /camera/image_raw
rqt
```

Trong `rqt`, vao `Plugins -> Visualization -> Image View`, chon `/camera/image_raw`.

IMU:

```bash
ros2 topic hz /imu/data
ros2 topic echo /imu/data --once
```

## Topic chinh

- `/cmd_vel`: lenh dua vao plugin chuyen dong Gazebo
- `/cmd_vel_input`: lenh thu cong tu ban phim
- `/arm_controller/command`: trajectory cho `joint1`, `joint2`
- `/arm_controller/target`: muc tieu thu cong cho tay may
- `/scan`
- `/camera/image_raw`
- `/camera/camera_info`
- `/imu/data`
- `/odom`
- `/sensors/status`

## Don repo truoc khi push

Khong push `build/`, `install/`, `log/`. `.gitignore` da bo qua cac thu muc do. Neu can don thu cong:

```bash
rm -rf build install log
find . -name __pycache__ -type d -prune -exec rm -rf {} +
```
