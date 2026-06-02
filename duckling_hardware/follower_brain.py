import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge
import cv2
import numpy as np
import sys



MAX_FOLLOWER_SPEED = 1
K_ANGULAR = 0.015
K_LINEAR = 0.005


DEGUB_CAMERA = True  # True daje możliwość podejrzenia obrazu z kamery na rqt_image_view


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

        if DEGUB_CAMERA:
            debug_topic = f'/model/{robot_name}/debug_image'
            self.debug_publisher = self.create_publisher(Image, debug_topic, 10)
        
        # do konwersji obrazów ROS na format OpenCV
        self.br = CvBridge()
        
        # pamięć o kierunku
        self.last_error_x = 0 

        if self.robot_name == 'follower_1':
            # magenta
            self.lower_color = np.array([140, 100, 100])
            self.upper_color = np.array([170, 255, 255])
            self.target_name = "RÓŻOWY (Lider)"
        elif self.robot_name == 'follower_2':
            # pomaranczowy
            self.lower_color = np.array([5, 100, 100])
            self.upper_color = np.array([25, 255, 255])
            self.target_name = "POMARAŃCZOWY (Follower 1)"
        else:
            self.lower_color = np.array([0, 0, 0])
            self.upper_color = np.array([0, 0, 0])
            self.target_name = "BRAK"
        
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
        mask = cv2.inRange(hsv, self.lower_color, self.upper_color)

        twist = Twist()
        target_found = False

        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        if len(contours) > 0:
            largest_contour = max(contours, key=cv2.contourArea)
            
            if cv2.contourArea(largest_contour) > 100:
                target_found = True
       
                x, y, w, h = cv2.boundingRect(largest_contour)
                cx = x + (w // 2)

                if DEGUB_CAMERA:
                    cy = y + (h // 2) 
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                    cv2.drawMarker(frame, (cx, cy), (0, 0, 255), markerType=cv2.MARKER_CROSS, markerSize=20, thickness=2)

              
                img_height, img_width, channels = frame.shape
                center_x = img_width // 2
                
                # Uchyb kątowy
                error_x = center_x - cx
                self.last_error_x = error_x
                twist.angular.z = error_x * K_ANGULAR
                

                target_height = 100.0  
                error_distance = target_height - h
                
                speed = error_distance * K_LINEAR
                if speed > MAX_FOLLOWER_SPEED: speed = MAX_FOLLOWER_SPEED
                elif speed < 0: speed = 0.0
                # strefa nieczulosci
                if abs(error_distance) < 5: speed = 0.0

                twist.linear.x = float(speed)
                
                if DEGUB_CAMERA:
                    try:
                        debug_msg = self.br.cv2_to_imgmsg(frame, encoding="bgr8")
                        self.debug_publisher.publish(debug_msg)
                    except Exception as e:
                        self.get_logger().error(f"Error publishing debug image: {e}")

        if not target_found:
            # Gdy zgubimy cel
            twist.linear.x = 0.0
            if self.last_error_x > 0:
                twist.angular.z = 0.5   
                self.get_logger().info(f"[{self.robot_name}] Szukam {self.target_name} w lewo...")
            else:
                twist.angular.z = -0.5  
                self.get_logger().info(f"[{self.robot_name}] Szukam {self.target_name} w prawo...")
        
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