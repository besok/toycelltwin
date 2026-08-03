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

    test_node = Node(
        package='toycell_description',
        executable='test_robot_1_move.py',
        output='screen',
        parameters=[
            {'robot_description': robot_description},
            {'robot_description_semantic': robot_description_semantic},
            {'robot_description_kinematics': kinematics_yaml},
            planning_pipelines,
            controllers_yaml,
            # moveit_py's PlanningComponent.plan() with no explicit args reads
            # its planning parameters from this plan_request_params.*
            # namespace on the node. Without these, planning_pipeline
            # defaults to an empty string and .plan() fails outright.
            {
                'plan_request_params.planning_pipeline': 'ompl',
                'plan_request_params.planner_id': 'RRTConnectkConfigDefault',
                'plan_request_params.planning_time': 5.0,
                'plan_request_params.planning_attempts': 5,
                'plan_request_params.max_velocity_scaling_factor': 0.5,
                'plan_request_params.max_acceleration_scaling_factor': 0.5,
            },
        ],
    )

    return LaunchDescription([test_node])