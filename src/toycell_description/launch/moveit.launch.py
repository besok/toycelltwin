import os

import yaml
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.substitutions import Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def load_yaml(path):
    with open(path, 'r') as f:
        return yaml.safe_load(f)


def generate_launch_description():
    pkg_share = get_package_share_directory('toycell_description')

    cell_xacro = os.path.join(pkg_share, 'urdf', 'cell.xacro')
    srdf_xacro = os.path.join(pkg_share, 'srdf', 'cell.srdf.xacro')

    robot_description = ParameterValue(Command(['xacro ', cell_xacro]), value_type=str)
    robot_description_semantic = ParameterValue(
        Command(['xacro ', srdf_xacro]), value_type=str
    )

    kinematics_yaml = load_yaml(os.path.join(pkg_share, 'config', 'cell_kinematics.yaml'))
    controllers_yaml = load_yaml(
        os.path.join(pkg_share, 'config', 'cell_moveit_controllers.yaml')
    )
    ompl_yaml = load_yaml(os.path.join(pkg_share, 'config', 'cell_ompl_planning.yaml'))

    planning_pipelines = {
        'planning_pipelines': {'pipeline_names': ['ompl']},
        'ompl': ompl_yaml,
    }


    move_group = Node(
        package='moveit_ros_move_group',
        executable='move_group',
        output='screen',
        parameters=[
            {'robot_description': robot_description},
            {'robot_description_semantic': robot_description_semantic},
            {'publish_robot_description_semantic': True},
            {'robot_description_kinematics': kinematics_yaml},
            planning_pipelines,
            controllers_yaml,
            {'allow_trajectory_execution': True},
        ],
    )

    return LaunchDescription([move_group])