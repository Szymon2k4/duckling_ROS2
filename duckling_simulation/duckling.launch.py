import os
from launch import LaunchDescription
from launch.actions import ExecuteProcess, LogInfo
from launch_ros.actions import Node




def generate_launch_description():
     SIMULATION_BRAIN = 0
     if SIMULATION_BRAIN == 1:
          sim_brain = 'follower_brain.py'
     else:
          sim_brain = 'follower_brainArUco.py'  
     return LaunchDescription([
        LogInfo(msg="=== URUCHAMIANIE SYSTEMU DUCKLING  ==="),

        # mostek lidera
        Node(package='ros_gz_bridge', executable='parameter_bridge', name='bridge_leader_cmd_vel', 
             arguments=['/model/leader/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist'], output='screen'),

        # mostki follower 1
        Node(package='ros_gz_bridge', executable='parameter_bridge', name='bridge_f1_cmd_vel', 
             arguments=['/model/follower_1/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist'], output='screen'),
        Node(package='ros_gz_bridge', executable='parameter_bridge', name='bridge_f1_camera', 
             arguments=['/world/duckling_world/model/follower_1/link/camera/sensor/rgb_camera/image@sensor_msgs/msg/Image[gz.msgs.Image'], output='screen'),

        # mostki follower 2
        Node(package='ros_gz_bridge', executable='parameter_bridge', name='bridge_f2_cmd_vel', 
             arguments=['/model/follower_2/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist'], output='screen'),
        Node(package='ros_gz_bridge', executable='parameter_bridge', name='bridge_f2_camera', 
             arguments=['/world/duckling_world/model/follower_2/link/camera/sensor/rgb_camera/image@sensor_msgs/msg/Image[gz.msgs.Image'], output='screen'),

       
        # Uruchomienie follower_brain dla obu robotów
        
        ExecuteProcess(cmd=['python3', sim_brain, 'follower_1'], output='screen'),
        ExecuteProcess(cmd=['python3', sim_brain, 'follower_2'], output='screen'),
        
        LogInfo(msg="=== SYSTEM URUCHOMIONY POPRAWNIE ===")
    ])