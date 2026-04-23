#!/usr/bin/env python3

from __future__ import annotations

from collections import defaultdict

import rclpy
from nav_msgs.msg import Odometry
from rclpy.node import Node
from sensor_msgs.msg import CameraInfo, Image, Imu, LaserScan
from std_msgs.msg import String


class SensorsNode(Node):
    def __init__(self) -> None:
        super().__init__("sensors_node")
        self.counts = defaultdict(int)
        self.status_pub = self.create_publisher(String, "/sensors/status", 10)

        self.create_subscription(Image, "/camera/image_raw", self.on_image, 10)
        self.create_subscription(CameraInfo, "/camera/camera_info", self.on_camera_info, 10)
        self.create_subscription(LaserScan, "/scan", self.on_scan, 10)
        self.create_subscription(Imu, "/imu/data", self.on_imu, 10)
        self.create_subscription(Odometry, "/odom", self.on_odom, 10)

        self.timer = self.create_timer(1.0, self.publish_status)
        self.get_logger().info("Monitoring camera, lidar, imu, and odom topics")

    def on_image(self, _: Image) -> None:
        self.counts["image"] += 1

    def on_camera_info(self, _: CameraInfo) -> None:
        self.counts["camera_info"] += 1

    def on_scan(self, _: LaserScan) -> None:
        self.counts["scan"] += 1

    def on_imu(self, _: Imu) -> None:
        self.counts["imu"] += 1

    def on_odom(self, _: Odometry) -> None:
        self.counts["odom"] += 1

    def publish_status(self) -> None:
        msg = String()
        msg.data = (
            f"image={self.counts['image']} "
            f"camera_info={self.counts['camera_info']} "
            f"scan={self.counts['scan']} "
            f"imu={self.counts['imu']} "
            f"odom={self.counts['odom']}"
        )
        self.status_pub.publish(msg)


def main() -> None:
    rclpy.init()
    node = SensorsNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
