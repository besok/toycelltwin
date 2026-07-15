import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    # Get package directory
    pkg_description = get_package_share_directory('toycell_description')
    
    # Path to xacro file
    xacro_file = os.path.join(pkg_description, 'urdf', 'cell.urdf.xacro')
    
    # Launch configurations
    rviz_config_file = LaunchConfiguration('rviz_config')
    
    # Declare launch arguments
    declare_rviz_config = DeclareLaunchArgument(
        name='rviz_config',
        default_value=os.path.join(pkg_description, 'rviz', 'display.rviz'),
        description='Absolute path to RViz config file'
    )
    
    # Robot State Publisher Node
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': Command(['xacro ', xacro_file])
        }]
    )
    
    # Joint State Publisher GUI Node
    joint_state_publisher_gui_node = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        name='joint_state_publisher_gui',
        output='screen'
    )
    
    # RViz2 Node
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_file]
    )
    
    return LaunchDescription([
        declare_rviz_config,
        robot_state_publisher_node,
        joint_state_publisher_gui_node,
        rviz_node
    ])
