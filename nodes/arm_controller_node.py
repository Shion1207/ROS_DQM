#!/usr/bin/env python3

from __future__ import annotations

import rclpy
from geometry_msgs.msg import Vector3
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint


class ArmControllerNode(Node):
    def __init__(self) -> None:
        super().__init__("arm_controller_node")
        self.publisher = self.create_publisher(
            JointTrajectory, "/arm_controller/command", 10
        )
        self.subscription = self.create_subscription(
            Vector3, "/arm_controller/target", self.on_target, 10
        )
        self.timer = self.create_timer(1.2, self.on_timer)
        self.manual_target: tuple[float, float, float] | None = None
        self.sequence = [
            (0.0, 0.0, 1.0),
            (0.55, 0.35, 1.0),
            (0.95, -0.10, 1.0),
            (0.25, -0.65, 1.0),
            (-0.75, 0.40, 1.0),
            (-0.20, 0.80, 1.0),
            (0.0, 0.0, 1.2),
        ]
        self.sequence_index = 0
        self.get_logger().info(
            "Publishing automatic arm trajectories on /arm_controller/command"
        )

    def publish_trajectory(self, joint1: float, joint2: float, duration: float) -> None:
        msg = JointTrajectory()
        msg.joint_names = ["joint1", "joint2"]

        point = JointTrajectoryPoint()
        point.positions = [joint1, joint2]
        point.time_from_start.sec = int(duration)
        point.time_from_start.nanosec = int((duration - int(duration)) * 1e9)
        msg.points = [point]
        self.publisher.publish(msg)

    def on_target(self, msg: Vector3) -> None:
        duration = msg.z if msg.z > 0.0 else 1.0
        self.manual_target = (msg.x, msg.y, duration)
        self.publish_trajectory(msg.x, msg.y, duration)

    def on_timer(self) -> None:
        if self.manual_target is not None:
            return

        joint1, joint2, duration = self.sequence[self.sequence_index]
        self.publish_trajectory(joint1, joint2, duration)
        self.sequence_index = (self.sequence_index + 1) % len(self.sequence)


def main() -> None:
    rclpy.init()
    node = ArmControllerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
