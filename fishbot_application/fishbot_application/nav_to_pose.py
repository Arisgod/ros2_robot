from geometry_msgs.msg import PoseStamped #acml话题节点订阅的相关消息接口类型
from nav2_simple_commander.robot_navigator import BasicNavigator #使用这个类将上边的消息接口转换为真正的订阅接口类型
import rclpy 

def main():
    rclpy.init()
    nav=BasicNavigator()#这个类继承了节点类，相当于初始化节点了
    nav.waitUntilNav2Active()#等待导航激活,如果没有初始化位姿，这个函数里有设置初始化位姿的函数
    goal_pose=PoseStamped()
    goal_pose.header.frame_id="map"
    goal_pose.header.stamp=nav.get_clock().now().to_msg()
    goal_pose.pose.position.x=2.0
    goal_pose.pose.position.y=1.0
    goal_pose.pose._orientation.w=1.0#四元数(仅描述旋转，xyzw，前三个是转轴w为角度)
    nav.goToPose(goal_pose) #发送去目标点的动作
    while not nav.isTaskComplete():
        feedback=nav.getFeedback()
        nav.get_logger().info(f"剩余距离：{feedback.distance_remaining}")
        #nav.cancelTask()超时取消
    result=nav.getResult()
    nav.get_logger().info(f"导航结果：{result}")
    # nav.goToPose中有spin相关功能
    #rclpy.spin(nav)
    #rclpy.shutdown()