import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge
import cv2
import numpy as np

class LaneFollower(Node):
    def __init__(self):
        super().__init__('lane_follower')
        self.declare_parameter('image_topic', '/camera/image_raw')
        self.declare_parameter('max_lin_vel', 0.2)
        self.declare_parameter('kp', 0.003)
        self.declare_parameter('base_speed', 0.08)
        image_topic = self.get_parameter('image_topic').value
        self.max_lin = self.get_parameter('max_lin_vel').value
        self.kp = self.get_parameter('kp').value
        self.base_speed = self.get_parameter('base_speed').value
        self.bridge = CvBridge()
        self.sub = self.create_subscription(Image, image_topic, self.image_cb, 1)
        self.pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.get_logger().info('Lane follower started, subscribing to: %s' % image_topic)

    def image_cb(self, msg: Image):
        try:
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().error('cv_bridge error: %s' % str(e))
            return
        h, w = cv_image.shape[:2]
        new_w = 320
        new_h = int(h * (new_w / w))
        img = cv2.resize(cv_image, (new_w, new_h))
        crop_y = int(new_h * 0.5)
        roi = img[crop_y:new_h, :]
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        lower = np.array([0, 0, 180])
        upper = np.array([255, 60, 255])
        mask = cv2.inRange(hsv, lower, upper)
        kernel = np.ones((5,5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if contours:
            c = max(contours, key=cv2.contourArea)
            M = cv2.moments(c)
            if M['m00'] != 0:
                cx = int(M['m10'] / M['m00'])
                cy = int(M['m01'] / M['m00'])
                center_x = new_w // 2
                error_x = cx - center_x
                angular_z = - float(self.kp) * float(error_x)
                max_ang = 1.0
                if angular_z > max_ang:
                    angular_z = max_ang
                if angular_z < -max_ang:
                    angular_z = -max_ang
                lin = self.base_speed * (1.0 - min(abs(angular_z), 0.9))
                twist = Twist()
                twist.linear.x = float(np.clip(lin, 0.0, self.max_lin))
                twist.angular.z = float(angular_z)
                self.pub.publish(twist)
                cv2.circle(roi, (cx, cy), 5, (0,255,0), -1)
                cv2.line(roi, (center_x,0), (center_x, roi.shape[0]), (255,0,0), 1)
            else:
                self.pub.publish(Twist())
        else:
            twist = Twist()
            twist.linear.x = 0.0
            twist.angular.z = 0.15
            self.pub.publish(twist)

def main(args=None):
    rclpy.init(args=args)
    node = LaneFollower()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
