import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.substitutions import Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    pkg_share = get_package_share_directory('toycell_description')
    cell_xacro = os.path.join(pkg_share, 'urdf', 'cell.xacro')
    rviz_config = os.path.join(pkg_share, 'rviz', 'cell.rviz')

    robot_description = ParameterValue(Command(['xacro ', cell_xacro]), value_type=str)


    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description}],
    )

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', rviz_config],
        output='screen',
    )

    return LaunchDescription([robot_state_publisher, rviz])