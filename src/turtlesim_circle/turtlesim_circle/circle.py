import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
import math

class CircleNode(Node):
    def __init__(self):
        super().__init__('circle_node')
        self.publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.pose_subscriber = self.create_subscription(Pose, '/turtle1/pose', self.pose_callback, 10)
        
        self.initial_x = None
        self.initial_y = None
        self.timer = self.create_timer(0.1, self.move_turtle)
        self.get_logger().info("Circle")

        self.vel_msg = Twist()
        self.has_started = False

    def pose_callback(self, msg):
        if self.initial_x is None:
            self.initial_x = msg.x
            self.initial_y = msg.y


        self.current_x = msg.x
        self.current_y = msg.y

    def move_turtle(self):
        if not hasattr(self, "current_x"):
            return  


        self.vel_msg.linear.x = 2.0
        self.vel_msg.angular.z = 1.8
        self.publisher.publish(self.vel_msg)


        distance = math.sqrt((self.current_x - self.initial_x)**2 + (self.current_y - self.initial_y)**2)
        if distance < 0.1 and self.has_started:
            self.get_logger().info("Completed!")
            self.vel_msg.linear.x = 0.0
            self.vel_msg.angular.z = 0.0
            self.publisher.publish(self.vel_msg)
            rclpy.shutdown()

        self.has_started = True

def main(args=None):
    rclpy.init(args=args)
    node = CircleNode()
    rclpy.spin(node)

if __name__ == '__main__':
    main()
