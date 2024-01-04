#!/usr/bin/env python3

import argparse
import rclpy
from rclpy.action import ActionClient
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

def main(args=None):
    rclpy.init(args=args)

    parser = argparse.ArgumentParser(description='Send joint trajectory action goal')
    parser.add_argument('base_link_to_limb1', type=float, help='Position for base_link_to_limb1')
    parser.add_argument('limb1_to_limb2', type=float, help='Position for limb1_to_limb2')
    parser.add_argument('limb2_to_limb3', type=float, help='Position for limb2_to_limb3')
    parser.add_argument('limb3_to_limb4', type=float, help='Position for limb3_to_limb4')
    parser.add_argument('time_to_reach', type=int, help='Time to reach the desired position in seconds')
    parser.add_argument('time_to_reach_ns', type=int, help='Time to reach the desired position in nanoseconds')
    args = parser.parse_args()

    # Create a ROS 2 node
    node = rclpy.create_node('trajectory_sender_node')

    # Create an Action Client for the FollowJointTrajectory action
    name_action_traj_base = "/armbot_system_controller/follow_joint_trajectory"
    action_client = ActionClient(node, FollowJointTrajectory, name_action_traj_base)

    # Wait for the action server to be available
    if not action_client.wait_for_server(timeout_sec=5.0):
        node.get_logger().error('Action server not available. Exiting...')
        return

    # Create a FollowJointTrajectory goal
    goal_msg = FollowJointTrajectory.Goal()
    goal_msg.trajectory = JointTrajectory()
    goal_msg.trajectory.joint_names = [ "base_link_to_limb1",
                                        "limb1_to_limb2",
                                        "limb2_to_limb3",
                                        "limb3_to_limb4"]

    # Create a trajectory point
    point = JointTrajectoryPoint()
     # Use the provided joint positions
    point.positions = [args.base_link_to_limb1,
                       args.limb1_to_limb2,
                       args.limb2_to_limb3,
                       args.limb3_to_limb4]
    point.time_from_start.sec = args.time_to_reach  # Use the provided time
    point.time_from_start.nanosec = args.time_to_reach_ns  # Use the provided time in nanoseconds

    # Add the trajectory point to the goal
    goal_msg.trajectory.points.append(point)

    # Send the goal to the action server
    future = action_client.send_goal_async(goal_msg)

    rclpy.spin_until_future_complete(node, future)

    if future.result() is not None:
        node.get_logger().info('Goal successfully completed.')
    else:
        node.get_logger().error('Goal failed to complete')

    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
