import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, Command, PathJoinSubstitution
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    pkg_name = 'ackerman_pkg' 
    package_dir = get_package_share_directory(pkg_name)
    
    bridge_config_file = os.path.join(package_dir, 'config', 'gz_bridge.yaml')
    ekf_config_path = os.path.join(package_dir, 'config', 'ekf.yaml')
    
    use_rviz = LaunchConfiguration('use_rviz')
    urdf_file = LaunchConfiguration('urdf_file')
    world_file = LaunchConfiguration('world_file')
    robot_name = LaunchConfiguration('robot_name')

    declare_use_rviz_cmd = DeclareLaunchArgument(
        'use_rviz', default_value='False', description='Whether to start RVIZ')

    declare_urdf_cmd = DeclareLaunchArgument(
        'urdf_file',
        default_value=os.path.join(package_dir, 'urdf', 'ackerman4.urdf'),
        description='Path to the URDF file')

    declare_world_cmd = DeclareLaunchArgument(
        'world_file',
        default_value=os.path.join(package_dir, 'worlds', '4farm.sdf'),
        description='Ignition Gazebo world file')

    declare_robot_name_cmd = DeclareLaunchArgument(
        'robot_name', default_value='ackerman_2', description='Robot name in sim')

    # 1. Robot State Publisher
    robot_description = ParameterValue(
        Command(['cat ', urdf_file]), value_type=str
    )

    start_robot_state_publisher_cmd = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'use_sim_time': True,
            'robot_description': robot_description
        }]
    )

    start_joint_state_publisher_cmd = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        name='joint_state_publisher',
        parameters=[{
            'use_sim_time': True,
            'publish_default_positions': True,
        }]
    )

    # 2. Ignition Gazebo Simulation
    ignition_gazebo_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                get_package_share_directory('ros_gz_sim'),
                'launch', 'gz_sim.launch.py'
            ])
        ]),
        launch_arguments={'gz_args': [LaunchConfiguration('gz_args_base', default='-r -v 4 '), world_file]}.items()
    )

    # 3. Spawn the Robot
    spawn_entity_cmd = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-topic', 'robot_description',
            '-name', robot_name,
            '-x','-8.0',
            '-y', '6.4707',
            '-z', '0.5' 
        ],
        output='screen'
    )

    # 4. ROS-GZ Bridge
    bridge_cmd = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        parameters=[{
            'config_file': bridge_config_file,
            'use_sim_time': True
        }],
        output='screen'
    )

    # 5. EKF Local Node (Odom -> Base Link)
    ekf_local_node = Node(
        package='robot_localization',
        executable='ekf_node',
        name='ekf_filter_node_odom',
        output='screen',
        parameters=[ekf_config_path],
        remappings=[('odometry/filtered', 'odometry/local')]
    )

    # 6. EKF Global Node (Map -> Odom)
    ekf_global_node = Node(
        package='robot_localization',
        executable='ekf_node',
        name='ekf_filter_node_map',
        output='screen',
        parameters=[ekf_config_path],
        remappings=[('odometry/filtered', 'odometry/global')]
    )

    # 7. NavSat Transform Node
    navsat_transform_node = Node(
        package='robot_localization',
        executable='navsat_transform_node',
        name='navsat_transform_node',
        output='screen',
        parameters=[ekf_config_path],
        remappings=[('gps/fix', 'gps'),
                    ('imu/data', 'imu'),
                    ('odometry/filtered', 'odometry/global')]
    )

    # 8. RVIZ2
    rviz_cmd = Node(
        condition=IfCondition(use_rviz),
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        parameters=[{'use_sim_time': True}]
    )

    ld = LaunchDescription()
    
    # Declare arguments
    ld.add_action(declare_use_rviz_cmd)
    ld.add_action(declare_urdf_cmd)
    ld.add_action(declare_world_cmd)
    ld.add_action(declare_robot_name_cmd)
    
    # Core state publishers (Immediate)
    ld.add_action(start_robot_state_publisher_cmd)
    ld.add_action(start_joint_state_publisher_cmd)
    
    # Launch Gazebo
    ld.add_action(ignition_gazebo_cmd)
    
    # Timed Actions to ensure Gazebo is ready before spawning and bridging
    ld.add_action(TimerAction(period=3.0, actions=[spawn_entity_cmd]))
    ld.add_action(TimerAction(period=5.0, actions=[bridge_cmd]))
    ld.add_action(TimerAction(period=7.0, actions=[ekf_local_node]))
    ld.add_action(TimerAction(period=8.0, actions=[ekf_global_node]))
    ld.add_action(TimerAction(period=9.0, actions=[navsat_transform_node]))
    ld.add_action(TimerAction(period=10.0, actions=[rviz_cmd]))

    return ld