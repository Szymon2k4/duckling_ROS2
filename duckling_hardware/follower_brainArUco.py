import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge
import cv2
import numpy as np
import sys

MAX_FOLLOWER_SPEED = 0.50 
K_ANGULAR = 0.015
K_LINEAR = 0.005

DEGUB_CAMERA = True  # True daje możliwość podejrzenia obrazu z kamery na rqt_image_view

class FollowerBrain(Node):
    def __init__(self, robot_name):
        super().__init__(f'{robot_name}_brain')
        self.robot_name = robot_name

        image_topic = f'/world/duckling_world/model/{robot_name}/link/camera/sensor/rgb_camera/image'
        cmd_vel_topic = f'/model/{robot_name}/cmd_vel'
        
        if DEGUB_CAMERA:
            debug_topic = f'/model/{robot_name}/debug_image'

        self.subscription = self.create_subscription(Image, image_topic, self.image_callback, 10)
        self.publisher = self.create_publisher(Twist, cmd_vel_topic, 10)
        self.debug_publisher = self.create_publisher(Image, debug_topic, 10)
        self.br = CvBridge()
        
        self.last_error_x = 0 
        self.frames_lost = 0
        self.max_frames_lost = 15
        self.last_known_twist = Twist()

        self.aruco_dict = cv2.aruco.Dictionary_get(cv2.aruco.DICT_4X4_50)
        self.aruco_params = cv2.aruco.DetectorParameters_create()

        if self.robot_name == 'follower_1':
            self.target_id = 1 
            self.target_name = "Id: 1 (Lider)"
        elif self.robot_name == 'follower_2':
            self.target_id = 2  
            self.target_name = "Id: 2 (Follower 1)"
        else:
            self.target_id = 0
            self.target_name = "BRAK"
            
        self.get_logger().info(f"Robot: {robot_name} gotowy. Szukam ArUco ID: {self.target_id}")

    def image_callback(self, data):
        try:
            frame = self.br.imgmsg_to_cv2(data, 'bgr8')
        except Exception as e:
            self.get_logger().error(f"Error converting image: {e}")
            return

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        corners, ids, rejected = cv2.aruco.detectMarkers(gray, self.aruco_dict, parameters=self.aruco_params)
        
        twist = Twist()
        target_found = False 

        if ids is not None:
            for i, marker_id in enumerate(ids):
                if marker_id[0] == self.target_id:
                    marker_corners = corners[i][0]
                    target_found = True
                    self.frames_lost = 0 
                    break 

        if target_found:
            cx = int(np.mean(marker_corners[:, 0]))
            
            left_height = np.linalg.norm(marker_corners[0] - marker_corners[3])
            right_height = np.linalg.norm(marker_corners[1] - marker_corners[2])
            avg_height = (left_height + right_height) / 2.0

            img_height, img_width, channels = frame.shape
            center_x = img_width // 2

            # Uchyb katowy
            error_x = center_x - cx
            self.last_error_x = error_x
            twist.angular.z = error_x * K_ANGULAR
            
            #uchyb liniowy
            target_height = 100.0  
            error_distance = target_height - avg_height
            
            speed = error_distance * K_LINEAR
            
            if speed > MAX_FOLLOWER_SPEED: speed = MAX_FOLLOWER_SPEED
            elif speed < 0: speed = 0.0
            
            if abs(error_distance) < 5: speed = 0.0

            twist.linear.x = float(speed)
            
            self.last_known_twist = twist
            self.publisher.publish(twist)

            
            if DEGUB_CAMERA:
                cv2.aruco.drawDetectedMarkers(frame, corners, ids)
                cy = int(np.mean(marker_corners[:, 1]))
                cv2.drawMarker(frame, (cx, cy), (0, 0, 255), markerType=cv2.MARKER_CROSS, markerSize=20, thickness=2)

        else:
            self.frames_lost += 1
            
            if self.frames_lost < self.max_frames_lost:
                self.publisher.publish(self.last_known_twist)
            else:
                twist.linear.x = 0.0
                if self.last_error_x > 0:
                    twist.angular.z = 0.2  
                    self.get_logger().info(f"[{self.robot_name}] Zgubiłem cel! Szukam {self.target_name} w lewo...") 
                else:
                    twist.angular.z = -0.2 
                    self.get_logger().info(f"[{self.robot_name}] Zgubiłem cel! Szukam {self.target_name} w prawo...")
                
                self.publisher.publish(twist)
                
        if DEGUB_CAMERA:
            try:
                debug_msg = self.br.cv2_to_imgmsg(frame, encoding="bgr8")
                self.debug_publisher.publish(debug_msg)
                
            except Exception as e:
                self.get_logger().error(f"Error publishing debug image: {e}")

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