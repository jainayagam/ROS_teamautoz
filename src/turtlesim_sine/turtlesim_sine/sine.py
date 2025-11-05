 

# import rclpy
# from rclpy.node import Node
# from geometry_msgs.msg import Twist
# from turtlesim.srv import TeleportAbsolute
# import math

# class SineWaveNode(Node):
#     def __init__(self):
#         super().__init__('sine_wave_node')
#         self.publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
#         self.client = self.create_client(TeleportAbsolute, '/turtle1/teleport_absolute')
#         self.timer = self.create_timer(0.05, self.move_turtle)

#         self.start_time = self.get_clock().now().seconds_nanoseconds()[0]
#         self.get_logger().info("Sine wave")
#         self.teleport()


#     def teleport(self):
#         client = self.create_client(TeleportAbsolute, '/turtle1/teleport_absolute')
#         orientation = TeleportAbsolute.Request()
#         orientation.x = 0.5
#         orientation.y = 5.5
#         orientation.theta = 0.0
        
#         future = client.call_async(orientation)
#         rclpy.spin_until_future_complete(self, future)
#         #self.get_logger().info("Teleported to left edge successfully!")

#     def move_turtle(self):
#         vel = Twist()
#         t = self.get_clock().now().seconds_nanoseconds()[0] - self.start_time

        
#         amplitude = 2.0
#         frequency = 1.0
#         linear_speed = 1.0

#         dx = linear_speed
#         dy = amplitude * frequency * math.cos(frequency * t)

#         vel.linear.x = math.sqrt(dx**2 + dy**2)
#         vel.angular.z = math.atan2(dy, dx)

#         self.publisher.publish(vel)

# def main(args=None):
#     rclpy.init(args=args)
#     node = SineWaveNode()
#     rclpy.spin(node)
#     rclpy.shutdown()

# if __name__ == '__main__':
#     main()


import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.srv import TeleportAbsolute
import math

class SineWaveNode(Node):
    def __init__(self):
        super().__init__('sine_wave_node')
        self.publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.client = self.create_client(TeleportAbsolute, '/turtle1/teleport_absolute')
        
        # Teleport before motion starts
        self.teleport()

        # Start motion
        self.start_time = self.get_clock().now().seconds_nanoseconds()[0]
        self.timer = self.create_timer(0.05, self.move_turtle)
        self.get_logger().info("Sine wave motion started")

    def teleport(self):
        while not self.client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info("Waiting for teleport service...")

        req = TeleportAbsolute.Request()
        req.x = 0.5
        req.y = 5.5
        req.theta = 0.0

        future = self.client.call_async(req)
        rclpy.spin_until_future_complete(self, future)
        self.get_logger().info("Teleported to left edge successfully!")

    def move_turtle(self):
        vel = Twist()
        t = self.get_clock().now().seconds_nanoseconds()[0] - self.start_time

        amplitude = 2.0
        frequency = 1.0
        linear_speed = 1.0

        dx = linear_speed
        dy = amplitude * frequency * math.cos(frequency * t)

        vel.linear.x = math.sqrt(dx**2 + dy**2)
        vel.angular.z = math.atan2(dy, dx)

        self.publisher.publish(vel)

def main(args=None):
    rclpy.init(args=args)
    node = SineWaveNode()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()
