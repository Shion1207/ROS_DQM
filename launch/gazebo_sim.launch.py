from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory

import os


def generate_launch_description():
    pkg_share = get_package_share_directory("robot_arm_bot")
    gazebo_only = os.path.join(pkg_share, "launch", "gazebo_only.launch.py")
    controllers = os.path.join(pkg_share, "launch", "controllers.launch.py")

    return LaunchDescription(
        [
            IncludeLaunchDescription(PythonLaunchDescriptionSource(gazebo_only)),
            IncludeLaunchDescription(PythonLaunchDescriptionSource(controllers)),
        ]
    )
