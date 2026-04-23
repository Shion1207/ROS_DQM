from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "base_mode",
                default_value="auto",
                description="Base controller mode: auto or manual",
            ),
            DeclareLaunchArgument(
                "enable_keyboard",
                default_value="false",
                description="Launch keyboard teleop node",
            ),
            Node(
                package="robot_arm_bot",
                executable="sensors_node.py",
                name="sensors_node",
                output="screen",
                parameters=[{"use_sim_time": True}],
            ),
            Node(
                package="robot_arm_bot",
                executable="arm_controller_node.py",
                name="arm_controller_node",
                output="screen",
                parameters=[{"use_sim_time": True}],
            ),
            Node(
                package="robot_arm_bot",
                executable="base_controller_node.py",
                name="base_controller_node",
                output="screen",
                parameters=[
                    {
                        "use_sim_time": True,
                        "mode": LaunchConfiguration("base_mode"),
                    }
                ],
            ),
            Node(
                package="robot_arm_bot",
                executable="keyboard_teleop_node.py",
                name="keyboard_teleop_node",
                output="screen",
                emulate_tty=True,
                condition=IfCondition(LaunchConfiguration("enable_keyboard")),
            ),
        ]
    )
