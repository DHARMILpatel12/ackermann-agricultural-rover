import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument

def generate_launch_description():
    use_sim_time = LaunchConfiguration('use_sim_time')
    
    declare_use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation (Gazebo) clock if true')

    # AMCL Node - Optimized for Turning in Repetitive Rows
    nav2_amcl = Node(
        package='nav2_amcl',
        executable='amcl',
        name='amcl',
        output='screen',
        parameters=[{
            'use_sim_time': use_sim_time,
            'robot_model_type': 'nav2_amcl::DifferentialMotionModel',
            'frame_id': 'map',
            'odom_frame_id': 'odom',
            'base_frame_id': 'base_footprint',
            
            # --- PARTICLE FILTER DENSITY ---
            'min_particles': 500,
            'max_particles': 4000, 
            
            # --- TURNING STABILITY (The Fix) ---
            # Update more frequently during rotation to prevent "skipping" rows
            'update_min_d': 0.1,    # Every 10cm
            'update_min_a': 0.08,   # Every 4.5 degrees (much faster response)
            
            # --- ODOMETRY NOISE (Alpha Parameters) ---
            # We increase rotational noise so AMCL trusts the Lidar more than the 
            # slipping wheels during the turn.
            'alpha1': 0.4, # Rotation noise from rotation
            'alpha2': 0.2, # Rotation noise from translation
            'alpha3': 0.2, # Translation noise from translation
            'alpha4': 0.4, # Translation noise from rotation
            
            # --- LASER SCAN LIMITING (Anti-Aliasing) ---
            'laser_min_range': 0.1,
            'laser_max_range': 4.0,   # Keep restricted to immediate rows
            'laser_max_beams': 120,   # Use more beams for better shape matching
            'laser_z_hit': 0.85,      # Slightly more flexible for turning
            'laser_z_rand': 0.05,
            
            # --- RECOVERY SETTINGS ---
            'recovery_alpha_slow': 0.0,
            'recovery_alpha_fast': 0.0,
            'lambda_short': 0.1,
        }]
    )

    # Lifecycle Manager
    nav2_lifecycle_manager = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        name='lifecycle_manager_localization',
        output='screen',
        parameters=[{'use_sim_time': use_sim_time},
                    {'autostart': True},
                    {'node_names': ['amcl']}]
    )

    return LaunchDescription([
        declare_use_sim_time_arg,
        nav2_amcl,
        nav2_lifecycle_manager
    ])