from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

import os


def generate_launch_description():
    pkg_share = get_package_share_directory("robot_arm_bot")
    urdf_path = os.path.join(pkg_share, "urdf", "robot.urdf")
    rviz_config = os.path.join(pkg_share, "rviz", "display.rviz")

    with open(urdf_path, "r", encoding="utf-8") as infp:
        robot_description = infp.read()

    return LaunchDescription(
        [
            Node(
                package="tf2_ros",
                executable="static_transform_publisher",
                name="base_footprint_to_base_link_tf",
                arguments=["0", "0", "0.10", "0", "0", "0", "base_footprint", "base_link"],
                output="screen",
            ),
            Node(
                package="joint_state_publisher_gui",
                executable="joint_state_publisher_gui",
                name="joint_state_publisher_gui",
                output="screen",
            ),
            Node(
                package="robot_state_publisher",
                executable="robot_state_publisher",
                name="robot_state_publisher",
                output="screen",
                parameters=[{"robot_description": robot_description}],
            ),
            Node(
                package="rviz2",
                executable="rviz2",
                name="rviz2",
                arguments=["-d", rviz_config],
                output="screen",
            ),
        ]
    )
