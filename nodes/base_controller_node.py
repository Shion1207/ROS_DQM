#!/usr/bin/env python3

from __future__ import annotations

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node


class BaseControllerNode(Node):
    def __init__(self) -> None:
        super().__init__("base_controller_node")
        self.declare_parameter("mode", "auto")
        self.mode = self.get_parameter("mode").get_parameter_value().string_value or "auto"
        if self.mode not in {"auto", "manual"}:
            self.get_logger().warn(
                f"Unsupported mode '{self.mode}', falling back to 'auto'"
            )
            self.mode = "auto"
        self.publisher = self.create_publisher(Twist, "/cmd_vel", 10)
        self.subscription = self.create_subscription(
            Twist, "/cmd_vel_input", self.on_cmd_vel_input, 10
        )
        self.timer = self.create_timer(0.1, self.on_timer)
        self.last_external_command_time = self.get_clock().now()
        self.external_timeout_sec = 0.5
        self.phase_time = 0.0
        self.phase_index = 0
        self.stop_sent = False
        self.square_sequence = [
            ("move", 4.0, 0.28, 0.0),
            ("pause", 1.2, 0.0, 0.0),
            ("rotate", 2.8, 0.0, 0.56),
            ("pause", 1.2, 0.0, 0.0),
            ("move", 4.0, 0.28, 0.0),
            ("pause", 1.2, 0.0, 0.0),
            ("rotate", 2.8, 0.0, 0.56),
            ("pause", 1.2, 0.0, 0.0),
            ("move", 4.0, 0.28, 0.0),
            ("pause", 1.2, 0.0, 0.0),
            ("rotate", 2.8, 0.0, 0.56),
            ("pause", 1.2, 0.0, 0.0),
            ("move", 4.0, 0.28, 0.0),
            ("pause", 1.2, 0.0, 0.0),
            ("rotate", 2.8, 0.0, 0.56),
            ("pause", 2.0, 0.0, 0.0),
        ]
        self.get_logger().info(f"Base controller mode: {self.mode}")

    def on_cmd_vel_input(self, msg: Twist) -> None:
        self.last_external_command_time = self.get_clock().now()
        self.stop_sent = False
        self.publisher.publish(msg)

    def on_timer(self) -> None:
        elapsed = (self.get_clock().now() - self.last_external_command_time).nanoseconds / 1e9
        if elapsed < self.external_timeout_sec:
            return

        if self.mode == "manual":
            if self.stop_sent:
                return
            self.publisher.publish(Twist())
            self.stop_sent = True
            return

        phase_kind, phase_duration, linear_x, angular_z = self.square_sequence[self.phase_index]
        msg = Twist()
        if phase_kind == "move":
            msg.linear.x = linear_x
        elif phase_kind == "rotate":
            msg.angular.z = angular_z
        self.publisher.publish(msg)

        self.phase_time += 0.1
        if self.phase_time >= phase_duration:
            self.phase_time = 0.0
            self.phase_index = (self.phase_index + 1) % len(self.square_sequence)


def main() -> None:
    rclpy.init()
    node = BaseControllerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
