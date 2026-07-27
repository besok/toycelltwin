#!/usr/bin/env python3
"""
publish_robot_description.py

Expands a xacro file and publishes the result as a latched
std_msgs/String on the given topic, matching the QoS convention
controller_manager expects for its 'robot_description' subscription.

Unlike robot_state_publisher, this does zero URDF validation -- it
doesn't care whether the file has any <link> elements at all, which is
exactly what's needed for the link-free robot_N_control.xacro files
(they only contain a <ros2_control> block).

Usage:
    publish_robot_description.py <topic> <xacro_file>
"""
import subprocess
import sys

import rclpy
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from std_msgs.msg import String


def main():
    if len(sys.argv) != 3:
        print(f"usage: {sys.argv[0]} <topic> <xacro_file>", file=sys.stderr)
        sys.exit(1)

    topic, xacro_file = sys.argv[1], sys.argv[2]

    result = subprocess.run(
        ['xacro', xacro_file], capture_output=True, text=True, check=True
    )
    description = result.stdout

    rclpy.init()
    node = Node('robot_description_publisher_' + topic.strip('/').replace('/', '_'))

    # transient_local (latched): controller_manager subscribes after this
    # node starts publishing, and still needs to receive the last message.
    qos = QoSProfile(depth=1)
    qos.durability = DurabilityPolicy.TRANSIENT_LOCAL
    qos.reliability = ReliabilityPolicy.RELIABLE

    pub = node.create_publisher(String, topic, qos)

    msg = String()
    msg.data = description
    pub.publish(msg)
    node.get_logger().info(f'published robot_description on {topic} ({len(description)} bytes)')

    # Stay alive: transient_local delivery requires the publisher to
    # still exist when a late subscriber (controller_manager) connects.
    rclpy.spin(node)


if __name__ == '__main__':
    main()