import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction, SetEnvironmentVariable
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, Command, PathJoinSubstitution
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from pathlib import Path

def generate_launch_description():
    pkg_name = 'ackerman_pkg' 
    package_dir = get_package_share_directory(pkg_name)
    
    # Configuration Files
    bridge_config_file = os.path.join(package_dir, 'config', 'gz_bridge.yaml')
    ekf_config_file = os.path.join(package_dir, 'config', 'ekf.yaml')
    
    # Launch Configurations
    use_rviz = LaunchConfiguration('use_rviz')
    urdf_file = LaunchConfiguration('urdf_file')
    world_file = LaunchConfiguration('world_file')
    robot_name = LaunchConfiguration('robot_name')

    # Declare Arguments
    declare_use_rviz_cmd = DeclareLaunchArgument(
        'use_rviz', default_value='True', description='Whether to start RVIZ')

    declare_urdf_cmd = DeclareLaunchArgument(
        'urdf_file',
        default_value=os.path.join(package_dir, 'urdf', 'ackerman4.urdf'),
        description='Path to the URDF file')

    # Changed to empty.sdf for your requirement
    declare_world_cmd = DeclareLaunchArgument(
        'world_file',
        default_value='empty.sdf', 
        description='Ignition Gazebo world file')

    declare_robot_name_cmd = DeclareLaunchArgument(
        'robot_name', default_value='ackerman_robot', description='Robot name in sim')

    # 1. Environment Variables (Critical for Gazebo to find your meshes/models)
    gz_resource_path = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=':'.join([
            os.path.join(package_dir, 'worlds'),
            str(Path(package_dir).parent.resolve())
        ])
    )

    # 2. Robot State Publisher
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

    # 3. Ignition Gazebo Simulation
    ignition_gazebo_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                get_package_share_directory('ros_gz_sim'),
                'launch', 'gz_sim.launch.py'
            ])
        ]),
        launch_arguments={'gz_args': [LaunchConfiguration('gz_args_base', default='-r -v 4 '), world_file]}.items()
    )

    # 4. Spawn the Robot
    spawn_entity_cmd = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-topic', 'robot_description',
            '-name', robot_name,
            '-z', '0.5' 
        ],
        output='screen'
    )

    # 5. ROS-GZ Bridge (Mapped to your sensors)
    bridge_cmd = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        parameters=[{
            'config_file': bridge_config_file,
            'use_sim_time': True
        }],
        output='screen'
    )

    # 6. RVIZ2
    rviz_cmd = Node(
        condition=IfCondition(use_rviz),
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        parameters=[{'use_sim_time': True}]
        # Add -d argument here if you have a saved .rviz config
    )

    # 7. Localization Nodes
    ekf_node = Node(
        package='robot_localization',
        executable='ekf_node',
        name='ekf_filter_node',
        output='screen',
        parameters=[ekf_config_file, {'use_sim_time': True}]
    )

    navsat_node = Node(
        package='robot_localization',
        executable='navsat_transform_node',
        name='navsat_transform',
        output='screen',
        parameters=[ekf_config_file, {'use_sim_time': True}],
        remappings=[
            ('imu/data', '/imu'),
            ('gps/fix', '/gps'),
            ('odometry/filtered', '/odometry/filtered')
        ]
    )

    ld = LaunchDescription()
    ld.add_action(gz_resource_path)
    ld.add_action(declare_use_rviz_cmd)
    ld.add_action(declare_urdf_cmd)
    ld.add_action(declare_world_cmd)
    ld.add_action(declare_robot_name_cmd)
    ld.add_action(start_robot_state_publisher_cmd)
    ld.add_action(ignition_gazebo_cmd)
    
    # Sequencing the start for stability
    ld.add_action(TimerAction(period=2.0, actions=[spawn_entity_cmd]))
    ld.add_action(TimerAction(period=4.0, actions=[bridge_cmd]))
    ld.add_action(TimerAction(period=5.0, actions=[ekf_node, navsat_node]))
    ld.add_action(TimerAction(period=6.0, actions=[rviz_cmd]))

    return ld