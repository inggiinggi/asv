#!/usr/bin/env python3
"""
steering_servo_node.py

Node ini menerima satu perintah sudut steering (dalam radian) pada topic
'/steering_cmd', lalu menyalinnya ke keempat topic servo individual yang
sudah di-bridge ke Gazebo lewat plugin JointPositionController:

    /servo/front_left_steering/cmd
    /servo/front_right_steering/cmd
    /servo/rear_left_steering/cmd
    /servo/rear_right_steering/cmd

Contoh penggunaan setelah node ini berjalan:

    # Servo ke posisi 90 derajat (1.57 rad)
    ros2 topic pub /steering_cmd std_msgs/msg/Float64 "data: 1.57" --once

    # Servo kembali ke posisi 0 derajat
    ros2 topic pub /steering_cmd std_msgs/msg/Float64 "data: 0.0" --once

Opsional: bisa diberi batas sudut (clamp) lewat parameter ROS 2
'max_steering_angle' (default 1.57 rad / 90 derajat) agar perintah yang
melebihi limit fisik joint (<limit lower="-1.57" upper="1.57".../> di URDF)
tidak dikirim ke Gazebo.
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64


class SteeringServoNode(Node):

    def __init__(self):
        super().__init__('steering_servo_node')

        # Parameter batas sudut steering, sesuai limit di URDF (±1.57 rad)
        self.declare_parameter('max_steering_angle', 1.57)
        self.max_angle = self.get_parameter('max_steering_angle').value

        # Subscriber: menerima perintah sudut tunggal dari user / node lain
        self.sub = self.create_subscription(
            Float64,
            '/steering_cmd',
            self.steering_cmd_callback,
            10
        )

        # Publisher ke 4 topic servo individual (nama harus sama persis
        # dengan <topic> pada masing-masing plugin JointPositionController
        # di gazebo_control.xacro)
        topic_names = [
            '/servo/front_left_steering/cmd',
            '/servo/front_right_steering/cmd',
            '/servo/rear_left_steering/cmd',
            '/servo/rear_right_steering/cmd',
        ]
        self.publishers_list = [
            self.create_publisher(Float64, topic, 10) for topic in topic_names
        ]

        self.get_logger().info(
            f'Steering Servo Node siap. Batas sudut: ±{self.max_angle:.2f} rad. '
            f'Kirim perintah ke /steering_cmd (std_msgs/Float64).'
        )

    def steering_cmd_callback(self, msg: Float64):
        angle = msg.data

        # Clamp sudut agar tidak melebihi limit fisik joint di URDF
        clamped_angle = max(-self.max_angle, min(self.max_angle, angle))
        if clamped_angle != angle:
            self.get_logger().warn(
                f'Sudut {angle:.3f} rad melebihi batas, dipangkas menjadi '
                f'{clamped_angle:.3f} rad.'
            )

        out_msg = Float64()
        out_msg.data = clamped_angle

        for pub in self.publishers_list:
            pub.publish(out_msg)

        self.get_logger().info(f'Steering diperintahkan ke {clamped_angle:.3f} rad')


def main(args=None):
    rclpy.init(args=args)
    node = SteeringServoNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()