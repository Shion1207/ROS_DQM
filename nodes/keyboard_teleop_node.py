#!/usr/bin/env python3

from __future__ import annotations

import select
import sys
import termios
import tty

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node


class KeyboardTeleopNode(Node):
    def __init__(self) -> None:
        super().__init__("keyboard_teleop_node")
        self.publisher = self.create_publisher(Twist, "/cmd_vel_input", 10)
        self.linear_speed = 0.35
        self.angular_speed = 0.9
        self.settings = termios.tcgetattr(sys.stdin)
        self.timer = self.create_timer(0.1, self.on_timer)
        self.get_logger().info(
            "Keyboard teleop ready: w/s forward-back, a/d rotate, x stop, q quit"
        )

    def read_key(self) -> str:
        tty.setraw(sys.stdin.fileno())
        ready, _, _ = select.select([sys.stdin], [], [], 0.0)
        key = sys.stdin.read(1) if ready else ""
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)
        return key

    def publish_twist(self, linear_x: float = 0.0, angular_z: float = 0.0) -> None:
        msg = Twist()
        msg.linear.x = linear_x
        msg.angular.z = angular_z
        self.publisher.publish(msg)

    def on_timer(self) -> None:
        key = self.read_key()
        if not key:
            self.publish_twist()
            return

        if key == "w":
            self.publish_twist(self.linear_speed, 0.0)
        elif key == "s":
            self.publish_twist(-self.linear_speed, 0.0)
        elif key == "a":
            self.publish_twist(0.0, self.angular_speed)
        elif key == "d":
            self.publish_twist(0.0, -self.angular_speed)
        elif key == "x":
            self.publish_twist()
        elif key == "q":
            self.publish_twist()
            raise KeyboardInterrupt

    def destroy_node(self) -> bool:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)
        return super().destroy_node()


def main() -> None:
    rclpy.init()
    node = KeyboardTeleopNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
