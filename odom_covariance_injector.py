#!/usr/bin/env python3
"""
Simple node to add covariance to odometry messages with zero covariance.
"""
import sys
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry


class OdomCovarianceInjector(Node):
    def __init__(self):
        super().__init__('odom_covariance_injector')
        
        # Parameters for covariance values
        self.declare_parameter('input_topic', '/warthog/platform/odom')
        self.declare_parameter('output_topic', '/warthog/platform/odom_with_cov')
        
        # Twist covariance diagonal: [vx, vy, vz, wx, wy, wz]
        self.declare_parameter('twist_cov_vx', 0.1)
        self.declare_parameter('twist_cov_vyaw', 0.05)
        
        input_topic = self.get_parameter('input_topic').value
        output_topic = self.get_parameter('output_topic').value
        
        self.vx_cov = self.get_parameter('twist_cov_vx').value ** 2
        self.vyaw_cov = self.get_parameter('twist_cov_vyaw').value ** 2
        
        self.sub = self.create_subscription(
            Odometry,
            input_topic,
            self.odom_callback,
            10
        )
        
        self.pub = self.create_publisher(Odometry, output_topic, 10)
        
        self.get_logger().info(f'Injecting covariance: vx={self.vx_cov}, vyaw={self.vyaw_cov}')
    
    def odom_callback(self, msg):
        # Set twist covariance
        msg.twist.covariance[0] = self.vx_cov      # vx
        msg.twist.covariance[7] = 1e-6             # vy
        msg.twist.covariance[14] = 1e-6            # vz 
        msg.twist.covariance[35] = self.vyaw_cov   # vyaw
        
        self.pub.publish(msg)


def main(args=None):
    try:
        rclpy.init(args=args)
        node = OdomCovarianceInjector()
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
    finally:
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main(sys.argv)
