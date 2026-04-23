cmake_minimum_required(VERSION 3.8)
project(robot_arm_bot)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY launch meshes rviz urdf worlds
  DESTINATION share/${PROJECT_NAME}
)

install(
  PROGRAMS
    nodes/arm_controller_node.py
    nodes/base_controller_node.py
    nodes/keyboard_teleop_node.py
    nodes/sensors_node.py
    tools/generate_mecanum_meshes.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
