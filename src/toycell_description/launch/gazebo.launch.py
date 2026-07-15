import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node

def launch_setup(context, *args, **kwargs):
    pkg_description = get_package_share_directory('toycell_description')
    xacro_file = os.path.join(pkg_description, 'urdf', 'cell.urdf.xacro')
    
    # Process xacro to get robot description string
    # We run 'xacro' command locally
    import subprocess
    try:
        robot_description_content = subprocess.check_output(['xacro', xacro_file]).decode('utf-8')
    except Exception as e:
        # Fallback if xacro command is not globally available in path (though it should be when sourced)
        robot_description_content = ""
        print(f"Error parsing xacro: {e}")

    # Node to publish robot state (TF)
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description_content,
            'use_sim_time': True
        }]
    )

    # Gazebo Sim Launch (using the standard ros_gz_sim launch helper)
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': '-r empty.sdf'}.items(),
    )

    # Spawn the cell model in Gazebo Sim
    spawn_model_node = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-name', 'toycell',
            '-string', robot_description_content,
            '-x', '0.0',
            '-y', '0.0',
            '-z', '0.0'
        ],
        output='screen'
    )

    # Bridge between ROS 2 and Gazebo Sim to sync clock and joint states
    # Note: ROS 2 Jazzy uses parameter-based configuration or bridge node
    bridge_node = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',
        ],
        output='screen'
    )

    return [
        robot_state_publisher_node,
        gazebo_launch,
        spawn_model_node,
        bridge_node
    ]

def generate_launch_description():
    return LaunchDescription([
        OpaqueFunction(function=launch_setup)
    ])
