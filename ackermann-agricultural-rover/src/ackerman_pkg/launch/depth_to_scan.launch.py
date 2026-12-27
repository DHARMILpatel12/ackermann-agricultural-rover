import os
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='depthimage_to_laserscan',
            executable='depthimage_to_laserscan_node',
            name='depthimage_to_laserscan',
            remappings=[
                # Map the node's internal names to your actual ROS topics
                ('depth', '/camera/depth'),
                ('depth_camera_info', '/camera/camera_info'),
                ('scan', '/scan')
            ],
            parameters=[{
                'use_sim_time': True,
                'scan_height': 10,       # Number of pixel rows to use for the scan
                'trace_time': 0.05,
                'range_min': 0.5,        # Ignore anything closer than 0.3m (the rover itself)
                'range_max': 10.0,       # Match the 'far' clip in your URDF
                'output_frame': 'camera_optical_link' # Match the name in your URDF
            }]
        )
    ])