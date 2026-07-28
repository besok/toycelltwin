import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.substitutions import Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch.actions import ExecuteProcess
from launch.actions import RegisterEventHandler
from launch.event_handlers import OnProcessExit


def generate_launch_description():
    pkg_share = get_package_share_directory('toycell_description')
    cell_xacro = os.path.join(pkg_share, 'urdf', 'cell.xacro')
    publisher_script = os.path.join(pkg_share, 'scripts', 'publish_robot_dsc.py')

    robot_description = ParameterValue(Command(['xacro ', cell_xacro]), value_type=str)

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description}],
    )

    nodes = [robot_state_publisher]

    prev_spawner = None

    for i in range(1, 5):
        robot_xacro = os.path.join(pkg_share, 'urdf', f'r{i}_control.xacro')
        controllers_yaml = os.path.join(pkg_share, 'config', f'controller_r{i}.yaml')

        cm_name = f'controller_manager_{i}'
        description_topic = f'/robot_{i}/robot_description'

        nodes.append(ExecuteProcess(
            cmd=['python3', publisher_script, description_topic, robot_xacro],
            output='screen',
        ))

        nodes.append(Node(
            package='controller_manager',
            executable='ros2_control_node',
            name=cm_name,
            parameters=[controllers_yaml],
            remappings=[('robot_description', description_topic)],
            output='screen',
        ))
        if prev_spawner is None:
            prev_spawner = Node(
                package='controller_manager',
                executable='spawner',
                arguments=['joint_state_broadcaster', '-c', cm_name],
            )
            nodes.append(prev_spawner)
        else:
            spawner = Node(
                package='controller_manager',
                executable='spawner',
                arguments=['joint_state_broadcaster', '-c', cm_name],
            )
            nodes.append(RegisterEventHandler(
                event_handler=OnProcessExit(
                    target_action=prev_spawner,
                    on_exit=[spawner],
                )
            ))
            prev_spawner = spawner

        current = Node(package='controller_manager', executable='spawner',
                       arguments=[f'robot_{i}_controller', '-c', cm_name], )
        nodes.append(RegisterEventHandler(
            event_handler=OnProcessExit(
                target_action=prev_spawner,
                on_exit=[current]
            )
        ))
        prev_spawner = current

    return LaunchDescription(nodes)
