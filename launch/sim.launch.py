from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from ament_index_python.packages import get_package_share_directory

import os


def generate_launch_description():
    pkg_share = get_package_share_directory("robot_arm_bot")
    gazebo_only = os.path.join(pkg_share, "launch", "gazebo_only.launch.py")
    controllers = os.path.join(pkg_share, "launch", "controllers.launch.py")
    rviz = os.path.join(pkg_share, "launch", "rviz_sim.launch.py")
    default_world = os.path.join(pkg_share, "worlds", "test_rect.world")

    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "world",
                default_value=default_world,
                description="Gazebo world path",
            ),
            DeclareLaunchArgument(
                "base_mode",
                default_value="auto",
                description="Base controller mode: auto or manual",
            ),
            DeclareLaunchArgument(
                "enable_keyboard",
                default_value="false",
                description="Enable keyboard teleoperation",
            ),
            DeclareLaunchArgument(
                "start_rviz",
                default_value="true",
                description="Launch RViz alongside Gazebo",
            ),
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(gazebo_only),
                launch_arguments={"world": LaunchConfiguration("world")}.items(),
            ),
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(controllers),
                launch_arguments={
                    "base_mode": LaunchConfiguration("base_mode"),
                    "enable_keyboard": LaunchConfiguration("enable_keyboard"),
                }.items(),
            ),
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(rviz),
                condition=IfCondition(LaunchConfiguration("start_rviz")),
            ),
        ]
    )
