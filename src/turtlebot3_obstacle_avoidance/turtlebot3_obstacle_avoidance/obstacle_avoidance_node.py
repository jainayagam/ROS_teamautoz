import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist

class ObstacleAvoidance(Node):
    def __init__(self):
        super().__init__('obstacle_avoidance_node')
        self.subscriber = self.create_subscription(LaserScan, '/scan', self.scanner, 10)
        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        self.get_logger().info("TurtleBot3 Obstacle Avoidance Node Started")

    def scanner(self, msg):
        fr = min(min(msg.ranges[0:10] + msg.ranges[-10:]), 10.0)
        lt = min(min(msg.ranges[80:100]), 10.0)
        rt = min(min(msg.ranges[260:280]), 10.0)

        cmd = Twist()
        safe_distance = 0.5

        if fr < safe_distance:
            cmd.linear.x = 0.0
            if rt < lt:
                cmd.angular.z = 0.5
            else:
                cmd.angular.z = -0.5
        elif lt < safe_distance:
            cmd.linear.x = 0.0
            cmd.angular.z = -0.5
        elif rt < safe_distance:
            cmd.linear.x = 0.0
            cmd.angular.z = 0.5
        else:
            cmd.linear.x = 0.2
            cmd.angular.z = 0.0

        self.publisher.publish(cmd)

def main(args=None):
    rclpy.init(args=args)
    node = ObstacleAvoidance()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
