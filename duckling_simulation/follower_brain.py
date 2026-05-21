import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge
import cv2
import numpy as np
import sys



MAX_FOLLOWER_SPEED = 0.25 
K_ANGULAR = 0.015
K_LINEAR = 0.00004 


class FollowerBrain(Node):
    def __init__(self, robot_name):
        super().__init__(f'{robot_name}_brain')
        self.robot_name = robot_name

        image_topic = f'/world/duckling_world/model/{robot_name}/link/camera/sensor/rgb_camera/image'
        cmd_vel_topic = f'/model/{robot_name}/cmd_vel'
        
        # subskrypcja obrazu z kamery
        self.subscription = self.create_subscription(Image, image_topic, self.image_callback, 10)
        # publikacja na cmd_vel
        self.publisher = self.create_publisher(Twist, cmd_vel_topic, 10)
        
        # do konwersji obrazów ROS na format OpenCV
        self.br = CvBridge()
        
        # pamięć o kierunku
        self.last_error_x = 0 
        
        self.get_logger().info(f"Robot: {robot_name}")

    def image_callback(self, data):
        # zamiana obrazu ROS na format OpenCV
        try:
            frame = self.br.imgmsg_to_cv2(data, 'bgr8')
        except Exception as e:
            self.get_logger().error(f"Error converting image: {e}")
            return

        #znalezienie obszaru do podążania (różowy kolor)
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        lower_pink = np.array([140, 100, 100])
        upper_pink = np.array([170, 255, 255])
        mask = cv2.inRange(hsv, lower_pink, upper_pink)

        M = cv2.moments(mask)
        twist = Twist()

        if M['m00'] > 0:
            cx = int(M['m10']/M['m00'])
            error_x = 320 - cx
            # error jest dodatni, gdy cel jest po lewej stronie, ujemny gdy po prawej
            self.last_error_x = error_x
            # regulator P dla obrotu

            twist.angular.z = error_x * K_ANGULAR
            
            
            area = M['m00'] / 255.0 # obszar rożowego obiektu
            target_area = 8000 
            error_distance = target_area - area
            # Regulator P ruchu do przodu
            speed = error_distance * K_LINEAR
            if speed > MAX_FOLLOWER_SPEED: speed = MAX_FOLLOWER_SPEED
            elif speed < 0: speed = 0.0
            # zabezpieczenie przed oscylacjami, gdy jesteśmy blisko celu
            if abs(error_distance) < 500: speed = 0.0

            twist.linear.x = float(speed)
            
        else:
            # Gdy zgubimy cel
            twist.linear.x = 0.0
            if self.last_error_x > 0:
                twist.angular.z = 0.5   # skrecamy w lewo
                self.get_logger().info(f"[{self.robot_name}] Szukam w lewo...")
            else:
                twist.angular.z = -0.5  # skrecamy w prawo
                self.get_logger().info(f"[{self.robot_name}] Szukam w prawo...")

        self.publisher.publish(twist)

def main(args=None):
    rclpy.init(args=args)
    
    robot_name = 'follower_1'
    if len(sys.argv) > 1:
        robot_name = sys.argv[1]

    node = FollowerBrain(robot_name)
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()