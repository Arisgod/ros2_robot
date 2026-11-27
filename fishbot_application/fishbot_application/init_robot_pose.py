from geometry_msgs.msg import PoseStamped #acml话题节点订阅的相关消息接口类型
from nav2_simple_commander.robot_navigator import BasicNavigator #使用这个类将上边的消息接口转换为真正的订阅接口类型
import rclpy 

def main():
    rclpy.init()
    nav=BasicNavigator()#这个类继承了节点类，相当于初始化节点了
    init_pose=PoseStamped()
    init_pose.header.frame_id="map"
    init_pose.header.stamp=nav.get_clock().now().to_msg()
    init_pose.pose.position.x=0.0#x和y根据初始的具体位置设置
    init_pose.pose.position.y=0.0
    init_pose.pose.position.z=0.0
    init_pose.pose._orientation.w=1.0#四元数
    nav.setInitialPose(init_pose)#初始化位姿
    nav.waitUntilNav2Active()#等待导航激活
    rclpy.spin(nav)
    rclpy.shutdown()