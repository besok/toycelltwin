import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.substitutions import Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    pkg_share = get_package_share_directory('toycell_description')
    xacro_file = os.path.join(pkg_share, 'urdf', 'cell.xacro')
    rviz_config = os.path.join(pkg_share, 'rviz', 'cell.rviz')

    robot_description = ParameterValue(Command(['xacro ', xacro_file]), value_type=str)

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description}],
    )

    # Publishes joint_states for every non-fixed joint (all four robots'
    # link_1..link_6) so robot_state_publisher has an angle to compute
    # each link's transform from. Without this, RViz can position fixed
    # frames (bases, rails, table) but nothing past each robot's base.
    joint_state_publisher_gui = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        output='screen',
    )

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', rviz_config],
        output='screen',
    )

    return LaunchDescription([
        robot_state_publisher,
        joint_state_publisher_gui,
        rviz,
    ])