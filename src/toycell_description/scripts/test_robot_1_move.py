#!/usr/bin/env python3
"""
test_robot_1_move.py

Smoke test: plan + execute a move of robot_1's arm to a pose above the
table, using moveit_py against the already-running control stack.

This proves planning, collision checking, and real execution (via
robot_1_controller's actual FollowJointTrajectory action) all chain
together correctly end to end.
"""
from geometry_msgs.msg import PoseStamped
from moveit.planning import MoveItPy


def main():
    moveit_py = MoveItPy(node_name='moveit_py_test_robot_1')
    robot_1_arm = moveit_py.get_planning_component('robot_1_manipulator')

    robot_1_arm.set_start_state_to_current_state()

    # Conservative target well within kr6_r700_2's ~0.7m reach.
    # robot_1 mounts on the top rail at approx (x=-0.6, y=0.69, z=0.89)
    # in world frame, facing -Y toward the table. This target sits
    # ~0.46m from that base -- comfortably reachable, roughly over the
    # table, well clear of the board regardless of its final thickness.
    target = PoseStamped()
    target.header.frame_id = 'world'
    target.pose.position.x = -0.4
    target.pose.position.y = 0.29
    target.pose.position.z = 0.99
    target.pose.orientation.w = 1.0

    robot_1_arm.set_goal_state(pose_stamped_msg=target, pose_link='robot_1_tool0')

    print('planning...')
    plan_result = robot_1_arm.plan()

    if plan_result:
        print('plan succeeded, executing...')
        moveit_py.execute(plan_result.trajectory, controllers=[])
        print('done')
    else:
        print('planning FAILED')


if __name__ == '__main__':
    main()