from geometry_msgs.msg import PoseStamped #acml话题节点订阅的相关消息接口类型
from nav2_simple_commander.robot_navigator import BasicNavigator #使用这个类将上边的消息接口转换为真正的订阅接口类型
import rclpy 

def main():
    rclpy.init()
    nav=BasicNavigator()#这个类继承了节点类，相当于初始化节点了
    nav.waitUntilNav2Active()#等待导航激活,如果没有初始化位姿，这个函数里有设置初始化位姿的函数
    goal_poses=[]#空列表
    goal_pose=PoseStamped()
    goal_pose.header.frame_id="map"
    goal_pose.header.stamp=nav.get_clock().now().to_msg()
    goal_pose.pose.position.x=2.0
    goal_pose.pose.position.y=1.0
    goal_pose.pose._orientation.w=1.0#四元数
    goal_poses.append(goal_pose)#往列表添加东西
    goal_pose1=PoseStamped()
    goal_pose1.header.frame_id="map"
    goal_pose1.header.stamp=nav.get_clock().now().to_msg()
    goal_pose1.pose.position.x=0.0
    goal_pose1.pose.position.y=1.0
    goal_pose1.pose._orientation.w=1.0#四元数
    goal_poses.append(goal_pose1)#往列表添加东西
    goal_pose2=PoseStamped()
    goal_pose2.header.frame_id="map"
    goal_pose2.header.stamp=nav.get_clock().now().to_msg()
    goal_pose2.pose.position.x=0.0
    goal_pose2.pose.position.y=0.0
    goal_pose2.pose._orientation.w=1.0#四元数
    goal_poses.append(goal_pose2)#往列表添加东西
    nav.followWaypoints(goal_poses) #发送去各个路点点的动作
    while not nav.isTaskComplete():
        feedback=nav.getFeedback()
        nav.get_logger().info(f"路点编号：{feedback.current_waypoint}")
        #nav.cancelTask()超时取消
    result=nav.getResult()
    nav.get_logger().info(f"导航结果：{result}")
    # nav.goToPose中有spin相关功能
    #rclpy.spin(nav)
    #rclpy.shutdown()